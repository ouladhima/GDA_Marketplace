---
name: comparaison-documents
description: Compare deux versions d'un document Word (.docx) ou PDF et produit une copie annotée de la nouvelle version — ajouts surlignés en vert, modifications en jaune, suppressions signalées par des commentaires (bulles Word ou notes PDF). À utiliser quand l'utilisateur demande de comparer deux documents, de voir ce qui a changé entre deux versions, de faire un « diff » ou un comparatif de contrat, proposition, cahier des charges, etc.
---

# Comparaison de documents

Produit une copie de la **nouvelle** version où chaque écart avec l'**ancienne** version est visible :

| Écart | Rendu Word (.docx) | Rendu PDF |
|---|---|---|
| Ajout | Surlignage **vert** | Surlignage vert |
| Modification | Surlignage **jaune** (option : bulle « Avant : … ») | Surlignage jaune + note avec l'ancien texte |
| Suppression | **Commentaire Word** (bulle) contenant le texte supprimé | Note PDF (bulle) contenant le texte supprimé |

<!-- TODO(métier) : confirmer la légende couleurs et le nom d'auteur des commentaires avec les utilisateurs. -->

## Prérequis

Python 3.10+ et les dépendances du plugin :

```bash
pip install -r ../../requirements.txt   # depuis le dossier de ce skill
```

Vérifie d'abord si elles sont déjà installées (`python -c "import docx, fitz"`) avant d'installer.

## Procédure

1. **Identifier les deux fichiers** : lequel est l'ancienne version (référence) et lequel est la nouvelle. En cas de doute (noms ambigus, dates), demande à l'utilisateur — l'ordre détermine le sens « ajout / suppression ».
2. **Vérifier les formats** : les deux fichiers doivent être du même type.
   - `.doc` → demander une conversion en `.docx` (ou utiliser LibreOffice `soffice --headless --convert-to docx` s'il est disponible).
   - Word vs PDF → convertir le Word en PDF puis comparer en PDF, en prévenant l'utilisateur.
3. **Lancer le script** (chemins relatifs au dossier de ce skill) :

   ```bash
   # Word
   python scripts/compare_docx.py ANCIEN.docx NOUVEAU.docx -o RESULTAT.docx --json
   # Option : ajouter une bulle « Avant : … » sur chaque modification
   python scripts/compare_docx.py ANCIEN.docx NOUVEAU.docx --detail-modifications

   # PDF
   python scripts/compare_pdf.py ANCIEN.pdf NOUVEAU.pdf -o RESULTAT.pdf --json
   ```

   Par défaut, la sortie est écrite à côté du nouveau fichier avec le suffixe `.compare.docx` / `.compare.pdf`. Ne jamais écraser les fichiers d'origine.
4. **Restituer à l'utilisateur** :
   - le chemin du fichier annoté ;
   - le décompte ajouts / modifications / suppressions ;
   - une **synthèse des changements significatifs** (à partir de la sortie `--json`) selon les critères de [reference/criteres-analyse.md](reference/criteres-analyse.md) : regrouper par thème, signaler en priorité les changements à fort impact.

## Fonctionnement et limites

- Alignement en deux temps : paragraphes (difflib), puis mots à l'intérieur des paragraphes appariés (similarité ≥ 50 %, réglable via `SEUIL_SIMILARITE`).
- La mise en forme d'origine est conservée : les runs sont découpés, pas réécrits.
- Les tableaux sont comparés paragraphe par paragraphe ; les en-têtes/pieds de page, zones de texte, notes de bas de page et images ne sont **pas** comparés.
- Les changements de mise en forme seule (gras, police…) ne sont pas détectés.
- PDF : texte extrait mot à mot ; un PDF scanné nécessite un OCR préalable. Les changements de mise en page peuvent produire des faux positifs.
- Très gros documents (> 200 pages) : le calcul peut être long.
