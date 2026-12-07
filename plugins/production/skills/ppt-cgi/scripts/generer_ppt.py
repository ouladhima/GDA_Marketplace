#!/usr/bin/env python3
"""Génère une présentation PowerPoint à partir du gabarit CGI et d'un plan JSON.

Usage :
  python generer_ppt.py --lister-layouts [--gabarit G.pptx]   # inspecte les mises en page du gabarit
  python generer_ppt.py plan.json -o presentation.pptx [--gabarit G.pptx]

Format de plan.json :
{
  "slides": [
    {"type": "titre",    "titre": "…", "sous_titre": "…"},
    {"type": "section",  "titre": "…"},
    {"type": "contenu",  "titre": "…", "puces": ["…", ["sous-puce", "sous-puce"], "…"], "notes": "…"},
    {"type": "deux_colonnes", "titre": "…", "gauche": ["…"], "droite": ["…"]},
    {"type": "fin",      "titre": "Merci"}
  ]
}
Une liste imbriquée dans "puces" = niveau d'indentation supplémentaire.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pptx import Presentation

DOSSIER = Path(__file__).resolve().parents[1]
GABARIT_DEFAUT = DOSSIER / "assets" / "gabarit-cgi.pptx"
CONFIG = DOSSIER / "config" / "layouts.json"


def charger(gabarit: Path):
    if gabarit.exists():
        return Presentation(str(gabarit))
    print(f"ATTENTION : gabarit introuvable ({gabarit}) — utilisation du modèle PowerPoint par défaut, "
          "le rendu ne respectera PAS la charte CGI.", file=sys.stderr)
    return Presentation()


def lister_layouts(prs):
    for i, layout in enumerate(prs.slide_layouts):
        print(f"[{i}] {layout.name}")
        for ph in layout.placeholders:
            print(f"     idx={ph.placeholder_format.idx:<3} type={ph.placeholder_format.type} nom={ph.name}")


def supprimer_slides_existantes(prs):
    liste = prs.slides._sldIdLst
    for sld in list(liste):
        prs.part.drop_rel(sld.rId)
        liste.remove(sld)


def trouver_layout(prs, nom):
    for layout in prs.slide_layouts:
        if layout.name == nom:
            return layout
    return None


def remplir_puces(placeholder, puces, niveau=0, premier=True):
    tf = placeholder.text_frame
    for item in puces:
        if isinstance(item, list):
            premier = remplir_puces(placeholder, item, niveau + 1, premier)
            continue
        para = tf.paragraphs[0] if premier else tf.add_paragraph()
        para.text = str(item)
        para.level = niveau
        premier = False
    return premier


def placeholder(slide, idx):
    for ph in slide.placeholders:
        if ph.placeholder_format.idx == idx:
            return ph
    return None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan", type=Path, nargs="?")
    ap.add_argument("-o", "--sortie", type=Path, default=Path("presentation.pptx"))
    ap.add_argument("--gabarit", type=Path, default=GABARIT_DEFAUT)
    ap.add_argument("--lister-layouts", action="store_true")
    args = ap.parse_args()

    prs = charger(args.gabarit)
    if args.lister_layouts:
        lister_layouts(prs)
        return
    if not args.plan:
        ap.error("plan JSON requis")

    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    if config.get("supprimer_slides_du_gabarit", True):
        supprimer_slides_existantes(prs)

    for n, s in enumerate(plan["slides"], 1):
        conf = config["types"].get(s["type"])
        if conf is None:
            sys.exit(f"Slide {n} : type inconnu « {s['type']} » (types : {', '.join(config['types'])})")
        layout = trouver_layout(prs, conf["layout"])
        if layout is None:
            print(f"ATTENTION : layout « {conf['layout']} » absent du gabarit, layout n°{conf.get('repli', 1)} utilisé.",
                  file=sys.stderr)
            layout = prs.slide_layouts[conf.get("repli", 1)]
        slide = prs.slides.add_slide(layout)

        for champ, idx in conf["placeholders"].items():
            valeur = s.get(champ)
            ph = placeholder(slide, idx)
            if valeur is None or ph is None:
                continue
            if isinstance(valeur, list):
                remplir_puces(ph, valeur)
            else:
                ph.text = str(valeur)
        if s.get("notes"):
            slide.notes_slide.notes_text_frame.text = s["notes"]

    prs.save(str(args.sortie))
    print(f"Présentation générée : {args.sortie} ({len(plan['slides'])} slides)")


if __name__ == "__main__":
    main()
