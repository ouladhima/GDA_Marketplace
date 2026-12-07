#!/usr/bin/env python3
"""Compare deux PDF (texte) et produit une copie annotée de la NOUVELLE version.

  - ajouts        -> surlignage vert
  - modifications -> surlignage jaune (note contenant l'ancien texte)
  - suppressions  -> note PDF (bulle) contenant le texte supprimé

Limite : PDF texte uniquement (un PDF scanné doit d'abord passer par un OCR).

Usage :
  python compare_pdf.py ANCIEN.pdf NOUVEAU.pdf [-o SORTIE.pdf] [--json]
"""
from __future__ import annotations

import argparse
import difflib
import json
import sys
from collections import defaultdict
from pathlib import Path

import fitz  # PyMuPDF

# TODO(métier) : aligner sur la légende retenue pour Word (compare_docx.py).
COULEURS = {"ajout": (0.4, 0.9, 0.4), "modification": (1.0, 0.9, 0.2)}
AUTEUR = "Comparaison IA"
LONGUEUR_MAX_CITATION = 500


def mots(doc):
    """Liste de (page, rect, mot) dans l'ordre de lecture."""
    res = []
    for i, page in enumerate(doc):
        for w in page.get_text("words", sort=True):
            res.append((i, fitz.Rect(w[:4]), w[4]))
    return res


def tronquer(s):
    return s if len(s) <= LONGUEUR_MAX_CITATION else s[:LONGUEUR_MAX_CITATION] + "…"


def surligner(doc, mots_b, j1, j2, nature, note=None):
    par_page = defaultdict(list)
    for page, rect, _ in mots_b[j1:j2]:
        par_page[page].append(rect)
    for page, rects in par_page.items():
        pg = doc[page]  # garder une référence à la page tant que l'annotation est modifiée
        annot = pg.add_highlight_annot(rects)
        annot.set_colors(stroke=COULEURS[nature])
        annot.set_info(title=AUTEUR, content=note or nature.capitalize())
        annot.update()


def noter(doc, mots_b, j, texte):
    if not mots_b:
        page, point = 0, fitz.Point(20, 20)
    else:
        page, rect, _ = mots_b[min(j, len(mots_b) - 1)]
        point = rect.tl
    pg = doc[page]
    annot = pg.add_text_annot(point, texte, icon="Comment")
    annot.set_info(title=AUTEUR)
    annot.update()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ancien", type=Path)
    ap.add_argument("nouveau", type=Path)
    ap.add_argument("-o", "--sortie", type=Path)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    doc_a, doc_b = fitz.open(args.ancien), fitz.open(args.nouveau)
    ma, mb = mots(doc_a), mots(doc_b)
    if not mb:
        sys.exit("Aucun texte extrait du nouveau PDF : document scanné ? (OCR nécessaire)")

    journal = []
    sm = difflib.SequenceMatcher(a=[m[2] for m in ma], b=[m[2] for m in mb], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        avant = " ".join(m[2] for m in ma[i1:i2])
        apres = " ".join(m[2] for m in mb[j1:j2])
        if tag == "insert":
            surligner(doc_b, mb, j1, j2, "ajout")
            journal.append({"type": "ajout", "page": mb[j1][0] + 1, "texte": tronquer(apres)})
        elif tag == "replace":
            surligner(doc_b, mb, j1, j2, "modification", f"Modifié. Avant : « {tronquer(avant)} »")
            journal.append({"type": "modification", "page": mb[j1][0] + 1, "avant": tronquer(avant), "apres": tronquer(apres)})
        elif tag == "delete":
            noter(doc_b, mb, j1, f"Supprimé : « {tronquer(avant)} »")
            journal.append({"type": "suppression", "page": mb[min(j1, len(mb) - 1)][0] + 1, "texte": tronquer(avant)})

    sortie = args.sortie or args.nouveau.with_name(args.nouveau.stem + ".compare.pdf")
    doc_b.save(sortie, garbage=3, deflate=True)
    compte = {k: sum(1 for c in journal if c["type"] == k) for k in ("ajout", "modification", "suppression")}
    print(f"Fichier annoté : {sortie}")
    print(f"Ajouts : {compte['ajout']} | Modifications : {compte['modification']} | Suppressions : {compte['suppression']}")
    if args.json:
        print(json.dumps(journal, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
