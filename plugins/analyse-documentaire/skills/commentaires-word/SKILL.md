---
name: commentaires-word
description: Ajoute des commentaires de relecture directement dans un fichier Word (.docx), sous forme de bulles dans la marge ancrées sur des passages précis. À utiliser quand l'utilisateur demande de relire, annoter ou commenter un document Word, ou de restituer une analyse sous forme de commentaires dans le fichier.
---

# Commentaires dans un fichier Word

Produit une copie du document avec de vrais commentaires Word (bulles, auteur, initiales), visibles dans Word en mode Révision.

## Prérequis

```bash
pip install -r ../../requirements.txt   # depuis le dossier de ce skill (python-docx >= 1.2.0)
```

## Procédure

1. **Lire le document** avec ses paragraphes numérotés :

   ```bash
   python scripts/add_comments.py DOCUMENT.docx --extraire
   ```

2. **Analyser le contenu** selon la demande de l'utilisateur et la grille de relecture de [reference/grille-relecture.md](reference/grille-relecture.md).
3. **Écrire un fichier JSON** de commentaires (dans un dossier temporaire, pas à côté du document de l'utilisateur) :

   ```json
   [
     {"ancre": "dans un délai de 30 jours", "commentaire": "Délai à confirmer avec le client : la proposition mentionne 45 jours."},
     {"ancre": "le Prestataire", "occurrence": 3, "commentaire": "Terme non défini dans le glossaire."},
     {"paragraphe": 12, "commentaire": "Paragraphe redondant avec la section 2.1."}
   ]
   ```

   Règles pour les ancres :
   - copier un extrait **exact** et **court** (quelques mots), contenu dans **un seul paragraphe** ;
   - si l'extrait apparaît plusieurs fois, préciser `occurrence` ;
   - pour commenter un paragraphe entier, utiliser `paragraphe` (numéro donné par `--extraire`).

4. **Appliquer** :

   ```bash
   python scripts/add_comments.py DOCUMENT.docx commentaires.json -o DOCUMENT.commente.docx --auteur "Relecteur IA"
   ```

5. **Vérifier la sortie** : si des commentaires sont « Non placés », corriger l'ancre et relancer sur le fichier **d'origine**.
6. **Restituer** : chemin du fichier commenté, nombre de commentaires, et un résumé des principaux points soulevés.

## Bonnes pratiques de rédaction des commentaires

- Un commentaire = une remarque actionnable (constat + suggestion).
- Ton neutre et professionnel, en français.
- Ne jamais modifier le texte du document : ce skill ajoute uniquement des commentaires.

## Limites

- Les en-têtes/pieds de page et zones de texte ne sont pas commentables par ce script.
- Pas de réponses à un commentaire existant (fil de discussion).
