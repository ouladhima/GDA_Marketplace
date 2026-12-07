"""Utilitaires Word partagés par les skills du plugin analyse-documentaire.

- parcours de tous les paragraphes (corps + tableaux, dans l'ordre du document) ;
- texte d'un paragraphe calculé de façon cohérente avec la liste de ses runs ;
- isolement d'une plage de caractères en runs dédiés (découpe des runs sans perte de mise en forme),
  pour pouvoir surligner ou commenter exactement un passage.
"""
from __future__ import annotations

import copy
from typing import Iterator, List

from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.text.run import Run

# Runs « visibles » d'un paragraphe : directs, dans un lien hypertexte, une insertion suivie ou un smartTag.
# Les runs dans <w:del> (suppressions suivies) sont volontairement ignorés.
_XPATH_RUNS = "./w:r | ./w:hyperlink/w:r | ./w:ins/w:r | ./w:smartTag/w:r | ./w:sdt/w:sdtContent/w:r"


def iter_paragraphes(conteneur) -> Iterator[Paragraph]:
    """Paragraphes d'un Document ou d'une cellule, tableaux compris, dans l'ordre de lecture."""
    for bloc in conteneur.iter_inner_content():
        if isinstance(bloc, Table):
            vus = set()
            for ligne in bloc.rows:
                for cellule in ligne.cells:
                    if cellule._tc in vus:  # cellules fusionnées renvoyées plusieurs fois
                        continue
                    vus.add(cellule._tc)
                    yield from iter_paragraphes(cellule)
        else:
            yield bloc


def runs(p: Paragraph) -> List[Run]:
    return [Run(r, p) for r in p._p.xpath(_XPATH_RUNS)]


def texte(p: Paragraph) -> str:
    return "".join(r.text for r in runs(p))


def _couper(run: Run, k: int) -> None:
    """Coupe `run` en deux au caractère k (la mise en forme rPr est conservée des deux côtés)."""
    contenu = run.text
    clone = copy.deepcopy(run._r)
    run._r.addnext(clone)
    run.text = contenu[:k]
    Run(clone, run._parent).text = contenu[k:]


def _couper_a(p: Paragraph, offset: int) -> None:
    pos = 0
    for run in runs(p):
        n = len(run.text)
        if pos < offset < pos + n:
            _couper(run, offset - pos)
            return
        pos += n


def isoler_plage(p: Paragraph, debut: int, fin: int) -> List[Run]:
    """Découpe les runs pour que [debut, fin[ corresponde exactement à des runs entiers, et les renvoie."""
    if fin <= debut:
        return []
    _couper_a(p, debut)
    _couper_a(p, fin)
    resultat, pos = [], 0
    for run in runs(p):
        n = len(run.text)
        if n and pos >= debut and pos + n <= fin:
            resultat.append(run)
        pos += n
    return resultat


def ancre_commentaire(p: Paragraph, debut: int | None = None, fin: int | None = None) -> List[Run]:
    """Runs sur lesquels poser un commentaire. Sans plage : tout le paragraphe.
    Garantit au moins un run (crée un run vide si le paragraphe est vide)."""
    if debut is None:
        cible = [r for r in runs(p) if r.text]
    else:
        cible = isoler_plage(p, debut, fin)
    if not cible:
        cible = [p.add_run("")]
    return cible
