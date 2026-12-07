#!/usr/bin/env python3
"""Compare deux documents Word et produit une copie annotée de la NOUVELLE version.

  - ajouts        -> surlignage vert
  - modifications -> surlignage jaune (option : commentaire avec l'ancien texte)
  - suppressions  -> commentaire Word (bulle) contenant le texte supprimé

Usage :
  python compare_docx.py ANCIEN.docx NOUVEAU.docx [-o SORTIE.docx] [--detail-modifications] [--json]
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))

from docx import Document  # noqa: E402
from docx.enum.text import WD_COLOR_INDEX  # noqa: E402

import docx_outils as dx  # noqa: E402

# TODO(métier) : valider la légende couleurs avec les utilisateurs Grand Angle.
COULEURS = {
    "ajout": WD_COLOR_INDEX.BRIGHT_GREEN,
    "modification": WD_COLOR_INDEX.YELLOW,
}
AUTEUR = "Comparaison IA"  # TODO(métier) : nom d'auteur affiché dans les bulles
INITIALES = "IA"
SEUIL_SIMILARITE = 0.5  # en dessous, deux paragraphes sont considérés comme différents (suppression + ajout)
LONGUEUR_MAX_CITATION = 500

TOKEN_RE = re.compile(r"\s+|\w+|[^\w\s]", re.UNICODE)


def tronquer(s: str) -> str:
    s = s.strip()
    return s if len(s) <= LONGUEUR_MAX_CITATION else s[:LONGUEUR_MAX_CITATION] + "…"


class Comparateur:
    def __init__(self, doc_b, detail_modifs: bool):
        self.doc = doc_b
        self.detail = detail_modifs
        self.journal = []  # liste des changements, pour le rapport

    # ---------- actions élémentaires ----------
    def surligner(self, p, debut, fin, nature):
        for run in dx.isoler_plage(p, debut, fin):
            run.font.highlight_color = COULEURS[nature]

    def commenter(self, p, texte, debut=None, fin=None):
        self.doc.add_comment(dx.ancre_commentaire(p, debut, fin), text=texte, author=AUTEUR, initials=INITIALES)

    # ---------- niveau paragraphe ----------
    def paragraphe_ajoute(self, p):
        t = dx.texte(p)
        if t.strip():
            self.surligner(p, 0, len(t), "ajout")
            self.journal.append({"type": "ajout", "texte": tronquer(t)})

    def paragraphes_supprimes(self, textes, ancre):
        textes = [t for t in textes if t.strip()]
        if not textes or ancre is None:
            return
        contenu = "\n".join(f"« {tronquer(t)} »" for t in textes)
        titre = "Paragraphe supprimé" if len(textes) == 1 else f"{len(textes)} paragraphes supprimés"
        self.commenter(ancre, f"{titre} :\n{contenu}")
        self.journal.append({"type": "suppression", "texte": contenu})

    def paragraphe_modifie(self, texte_a, p):
        tb_txt = dx.texte(p)
        ta, tb = TOKEN_RE.findall(texte_a), TOKEN_RE.findall(tb_txt)
        sm = difflib.SequenceMatcher(a=ta, b=tb, autojunk=False)
        surlignages, commentaires, pos = [], [], 0
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            avant, apres = "".join(ta[i1:i2]), "".join(tb[j1:j2])
            if tag in ("insert", "replace") and apres.strip():
                nature = "ajout" if tag == "insert" else "modification"
                surlignages.append((pos, pos + len(apres), nature))
                self.journal.append({"type": nature, "avant": avant or None, "apres": apres})
                if nature == "modification" and self.detail and avant.strip():
                    commentaires.append((pos, pos + len(apres), f"Modifié. Avant : « {tronquer(avant)} »"))
            elif tag == "delete" and avant.strip():
                # ancre : le mot qui suit la suppression (ou le précédent en fin de paragraphe)
                if j1 < len(tb):
                    d, f = pos, pos + len(tb[j1])
                else:
                    d, f = max(0, pos - len(tb[-1])) if tb else 0, pos
                commentaires.append((d, f, f"Supprimé : « {tronquer(avant)} »"))
                self.journal.append({"type": "suppression", "texte": tronquer(avant)})
            pos += len(apres)
        # Les découpes de runs ne modifient pas le texte : les positions restent valides.
        for d, f, nature in surlignages:
            self.surligner(p, d, f, nature)
        for d, f, msg in commentaires:
            self.commenter(p, msg, d, f) if f > d else self.commenter(p, msg)

    # ---------- alignement global ----------
    def comparer(self, doc_a):
        pa = [dx.texte(p) for p in dx.iter_paragraphes(doc_a)]
        pbs = list(dx.iter_paragraphes(self.doc))
        pb = [dx.texte(p) for p in pbs]

        def ancre(j):  # paragraphe B sur lequel accrocher une suppression située avant B[j]
            if not pbs:
                return None
            return pbs[j] if j < len(pbs) else pbs[-1]

        sm = difflib.SequenceMatcher(a=pa, b=pb, autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            if tag == "insert":
                for p in pbs[j1:j2]:
                    self.paragraphe_ajoute(p)
            elif tag == "delete":
                self.paragraphes_supprimes(pa[i1:i2], ancre(j2))
            else:  # replace : appariement glouton des paragraphes similaires
                ia = i1
                for j in range(j1, j2):
                    meilleur, score = None, SEUIL_SIMILARITE
                    for k in range(ia, i2):
                        r = difflib.SequenceMatcher(a=pa[k], b=pb[j], autojunk=False).ratio()
                        if r > score:
                            meilleur, score = k, r
                    if meilleur is None:
                        self.paragraphe_ajoute(pbs[j])
                        continue
                    self.paragraphes_supprimes(pa[ia:meilleur], pbs[j])
                    self.paragraphe_modifie(pa[meilleur], pbs[j])
                    ia = meilleur + 1
                self.paragraphes_supprimes(pa[ia:i2], ancre(j2))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ancien", type=Path)
    ap.add_argument("nouveau", type=Path)
    ap.add_argument("-o", "--sortie", type=Path)
    ap.add_argument("--detail-modifications", action="store_true",
                    help="ajoute aussi un commentaire « Avant : … » sur chaque modification")
    ap.add_argument("--json", action="store_true", help="affiche le détail des changements en JSON")
    args = ap.parse_args()

    sortie = args.sortie or args.nouveau.with_name(args.nouveau.stem + ".compare.docx")
    doc_b = Document(str(args.nouveau))
    comp = Comparateur(doc_b, args.detail_modifications)
    comp.comparer(Document(str(args.ancien)))
    doc_b.save(str(sortie))

    compte = {k: sum(1 for c in comp.journal if c["type"] == k) for k in ("ajout", "modification", "suppression")}
    print(f"Fichier annoté : {sortie}")
    print(f"Ajouts : {compte['ajout']} | Modifications : {compte['modification']} | Suppressions : {compte['suppression']}")
    if args.json:
        print(json.dumps(comp.journal, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
