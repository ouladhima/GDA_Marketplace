#!/usr/bin/env python3
"""Génère un document Word à partir du gabarit CGI et d'un contenu JSON.

Usage :
  python generer_word.py --lister-styles [--gabarit G.docx]
  python generer_word.py contenu.json -o document.docx [--gabarit G.docx]

Format de contenu.json :
{
  "champs": {"TITRE": "…", "CLIENT": "…", "DATE": "…"},   # remplace {{TITRE}} etc. dans le gabarit
  "blocs": [
    {"type": "titre", "niveau": 1, "texte": "…"},
    {"type": "paragraphe", "texte": "…"},
    {"type": "puces", "elements": ["…", "…"]},
    {"type": "numeros", "elements": ["…", "…"]},
    {"type": "tableau", "entetes": ["Col 1", "Col 2"], "lignes": [["a", "b"]]},
    {"type": "saut_page"}
  ]
}
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_BREAK

DOSSIER = Path(__file__).resolve().parents[1]
GABARIT_DEFAUT = DOSSIER / "assets" / "gabarit-cgi.docx"
CONFIG = DOSSIER / "config" / "styles.json"


def charger(gabarit: Path):
    if gabarit.exists():
        return Document(str(gabarit))
    print(f"ATTENTION : gabarit introuvable ({gabarit}) — modèle Word par défaut utilisé, "
          "le rendu ne respectera PAS la charte CGI.", file=sys.stderr)
    return Document()


def remplacer_champs(doc, champs: dict):
    """Remplace {{CLE}} dans le corps, les tableaux, en-têtes et pieds de page."""
    if not champs:
        return

    def traiter(paragraphes):
        for p in paragraphes:
            if "{{" not in p.text:
                continue
            for run in p.runs:  # cas simple : la balise est dans un seul run (formatage conservé)
                for cle, val in champs.items():
                    run.text = run.text.replace("{{" + cle + "}}", str(val))
            if "{{" in p.text:  # balise découpée sur plusieurs runs : on réécrit le paragraphe
                t = p.text
                for cle, val in champs.items():
                    t = t.replace("{{" + cle + "}}", str(val))
                for run in p.runs[1:]:
                    run._r.getparent().remove(run._r)
                p.runs[0].text = t

    def tous(conteneur):
        yield from conteneur.paragraphs
        for table in conteneur.tables:
            for ligne in table.rows:
                for cellule in ligne.cells:
                    yield from tous(cellule)

    traiter(tous(doc))
    for section in doc.sections:
        for partie in (section.header, section.footer, section.first_page_header, section.first_page_footer):
            traiter(tous(partie))


def style(doc, nom, repli=None):
    try:
        return doc.styles[nom]
    except KeyError:
        if repli:
            print(f"ATTENTION : style « {nom} » absent du gabarit, « {repli} » utilisé.", file=sys.stderr)
            return style(doc, repli)
        print(f"ATTENTION : style « {nom} » absent du gabarit, style par défaut utilisé.", file=sys.stderr)
        return None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("contenu", type=Path, nargs="?")
    ap.add_argument("-o", "--sortie", type=Path, default=Path("document.docx"))
    ap.add_argument("--gabarit", type=Path, default=GABARIT_DEFAUT)
    ap.add_argument("--lister-styles", action="store_true")
    args = ap.parse_args()

    doc = charger(args.gabarit)
    if args.lister_styles:
        for s in doc.styles:
            print(f"{s.type!s:<28} {s.name}")
        return
    if not args.contenu:
        ap.error("contenu JSON requis")

    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))["styles"]
    contenu = json.loads(args.contenu.read_text(encoding="utf-8"))
    remplacer_champs(doc, contenu.get("champs", {}))

    for b in contenu["blocs"]:
        t = b["type"]
        if t == "titre":
            niveau = int(b.get("niveau", 1))
            doc.add_paragraph(b["texte"], style=style(doc, cfg["titres"][niveau - 1], f"Heading {niveau}"))
        elif t == "paragraphe":
            doc.add_paragraph(b["texte"], style=style(doc, cfg["paragraphe"]))
        elif t in ("puces", "numeros"):
            st = style(doc, cfg[t], "List Bullet" if t == "puces" else "List Number")
            for e in b["elements"]:
                doc.add_paragraph(str(e), style=st)
        elif t == "tableau":
            entetes, lignes = b.get("entetes", []), b.get("lignes", [])
            ncol = len(entetes) or max(len(l) for l in lignes)
            table = doc.add_table(rows=0, cols=ncol)
            st = style(doc, cfg["tableau"], "Table Grid")
            if st is not None:
                table.style = st
            for i, ligne in enumerate(([entetes] if entetes else []) + lignes):
                cells = table.add_row().cells
                for j, val in enumerate(ligne):
                    cells[j].text = str(val)
                    if i == 0 and entetes:
                        for run in cells[j].paragraphs[0].runs:
                            run.bold = True
        elif t == "saut_page":
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        else:
            sys.exit(f"Type de bloc inconnu : {t}")

    doc.save(str(args.sortie))
    print(f"Document généré : {args.sortie}")


if __name__ == "__main__":
    main()
