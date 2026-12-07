#!/usr/bin/env python3
"""Ajoute des commentaires Word (bulles dans la marge) sur des passages précis d'un .docx.

Usage :
  python add_comments.py DOCUMENT.docx --extraire                 # affiche les paragraphes numérotés
  python add_comments.py DOCUMENT.docx commentaires.json [-o SORTIE.docx] [--auteur "Relecteur IA"]

Format de commentaires.json :
[
  {"ancre": "texte exact à commenter", "commentaire": "Remarque…", "occurrence": 1},
  {"paragraphe": 12, "commentaire": "Remarque sur tout le paragraphe 12"}
]
  - "ancre"      : extrait EXACT du document (contenu dans un seul paragraphe) ;
  - "occurrence" : n-ième apparition de l'ancre (défaut 1) ;
  - "paragraphe" : à la place de l'ancre, numéro de paragraphe donné par --extraire ;
  - "auteur"     : optionnel, surcharge --auteur pour ce commentaire.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))

from docx import Document  # noqa: E402

import docx_outils as dx  # noqa: E402

AUTEUR_DEFAUT = "Relecteur IA"  # TODO(métier) : nom d'auteur affiché dans les bulles


def initiales(nom: str) -> str:
    return "".join(m[0] for m in nom.split() if m)[:3].upper() or "IA"


def trouver(paragraphes, ancre: str, occurrence: int):
    vu = 0
    for p in paragraphes:
        t, debut = dx.texte(p), 0
        while (i := t.find(ancre, debut)) != -1:
            vu += 1
            if vu == occurrence:
                return p, i, i + len(ancre)
            debut = i + 1
    return None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("document", type=Path)
    ap.add_argument("commentaires", type=Path, nargs="?")
    ap.add_argument("-o", "--sortie", type=Path)
    ap.add_argument("--auteur", default=AUTEUR_DEFAUT)
    ap.add_argument("--extraire", action="store_true", help="affiche les paragraphes numérotés puis quitte")
    args = ap.parse_args()

    doc = Document(str(args.document))
    paragraphes = list(dx.iter_paragraphes(doc))

    if args.extraire:
        for n, p in enumerate(paragraphes):
            t = dx.texte(p)
            if t.strip():
                print(f"[{n}] ({p.style.name}) {t}")
        return
    if not args.commentaires:
        ap.error("fichier de commentaires JSON requis (ou --extraire)")

    demandes = json.loads(args.commentaires.read_text(encoding="utf-8"))
    ok, echecs = 0, []
    for d in demandes:
        auteur = d.get("auteur", args.auteur)
        if "paragraphe" in d:
            n = int(d["paragraphe"])
            if not 0 <= n < len(paragraphes):
                echecs.append({**d, "erreur": "numéro de paragraphe hors limites"})
                continue
            cible = dx.ancre_commentaire(paragraphes[n])
        else:
            res = trouver(paragraphes, d["ancre"], int(d.get("occurrence", 1)))
            if res is None:
                echecs.append({**d, "erreur": "ancre introuvable (texte exact, dans un seul paragraphe ?)"})
                continue
            p, debut, fin = res
            cible = dx.ancre_commentaire(p, debut, fin)
        doc.add_comment(cible, text=d["commentaire"], author=auteur, initials=initiales(auteur))
        ok += 1

    sortie = args.sortie or args.document.with_name(args.document.stem + ".commente.docx")
    doc.save(str(sortie))
    print(f"Fichier commenté : {sortie}")
    print(f"Commentaires ajoutés : {ok} / {len(demandes)}")
    if echecs:
        print("Non placés :")
        print(json.dumps(echecs, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
