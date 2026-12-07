---
name: word-cgi
description: Crée un document Word (.docx) au format CGI à partir du gabarit officiel — page de garde, titres hiérarchisés, paragraphes, listes, tableaux. À utiliser quand l'utilisateur demande un livrable Word, un compte rendu, une note, un rapport ou une proposition au format CGI / Grand Angle.
---

# Document Word au format CGI

## Prérequis

```bash
pip install -r ../../requirements.txt   # depuis le dossier de ce skill
```

Le gabarit officiel doit être présent dans `assets/gabarit-cgi.docx` (voir `assets/LISEZMOI.md`). S'il manque, le script prévient que la charte n'est pas respectée : relayer cet avertissement.

## Procédure

1. **Cadrer** : type de livrable (voir [reference/types-livrables.md](reference/types-livrables.md)), destinataire, sources à utiliser.
2. **Rédiger le contenu** en suivant la structure type du livrable.
3. **Écrire le JSON** (format décrit en tête de `scripts/generer_word.py`) :

   ```json
   {
     "champs": {"TITRE": "Compte rendu – Comité Grand Angle", "DATE": "07/12/2026"},
     "blocs": [
       {"type": "titre", "niveau": 1, "texte": "Contexte"},
       {"type": "paragraphe", "texte": "…"},
       {"type": "puces", "elements": ["…", "…"]},
       {"type": "tableau", "entetes": ["Action", "Responsable", "Échéance"], "lignes": [["…", "…", "…"]]}
     ]
   }
   ```

4. **Générer** :

   ```bash
   python scripts/generer_word.py contenu.json -o "Livrable.docx"
   ```

5. **Restituer** : chemin du fichier, plan du document, avertissements éventuels (gabarit ou style absent).

## Limites actuelles

- Pas de gras/italique à l'intérieur d'un paragraphe, ni d'images. <!-- TODO : à ajouter selon les besoins -->
- Le sommaire (table des matières) se met à jour à l'ouverture dans Word (F9).
