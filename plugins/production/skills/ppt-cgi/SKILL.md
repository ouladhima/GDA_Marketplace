---
name: ppt-cgi
description: Crée une présentation PowerPoint (.pptx) au format CGI à partir du gabarit officiel — titre, sections, contenus à puces, deux colonnes, notes orateur. À utiliser quand l'utilisateur demande un PowerPoint, des slides, un deck ou une présentation CGI / Grand Angle.
---

# Présentation PowerPoint au format CGI

## Prérequis

```bash
pip install -r ../../requirements.txt   # depuis le dossier de ce skill
```

Le gabarit officiel doit être présent dans `assets/gabarit-cgi.pptx` (voir `assets/LISEZMOI.md`). S'il manque, le script fonctionne mais **prévient** que la charte n'est pas respectée : relayer cet avertissement à l'utilisateur.

## Procédure

1. **Cadrer** : objectif, public, durée / nombre de slides, messages clés. Poser au plus 2-3 questions si la demande est floue.
2. **Construire le plan** en appliquant les règles de [reference/charte-ppt.md](reference/charte-ppt.md) :
   - un message par slide, titre = la conclusion de la slide (pas un simple thème) ;
   - 3 à 6 puces par slide, phrases courtes ;
   - détails et chiffres sources dans les notes orateur.
3. **Écrire le plan JSON** (format décrit en tête de `scripts/generer_ppt.py`) :

   ```json
   {"slides": [
     {"type": "titre", "titre": "Grand Angle", "sous_titre": "Comité de pilotage – décembre 2026"},
     {"type": "contenu", "titre": "Trois chantiers prioritaires", "puces": ["…", ["détail"], "…"], "notes": "…"},
     {"type": "fin", "titre": "Merci"}
   ]}
   ```

   Types disponibles : `titre`, `section`, `contenu`, `deux_colonnes`, `fin` (définis dans `config/layouts.json`).
4. **Générer** :

   ```bash
   python scripts/generer_ppt.py plan.json -o "Presentation.pptx"
   ```

5. **Restituer** : chemin du fichier, plan des slides, et avertissements éventuels (gabarit absent, layout manquant).

## Limites actuelles

- Pas encore de graphiques, tableaux ni images. <!-- TODO : à ajouter selon les besoins -->
- Le texte trop long n'est pas réduit automatiquement : respecter les limites de la charte.
