# Points à compléter

Rechercher `TODO` dans le dépôt pour retrouver chaque emplacement.

## 1. Décisions transverses

- [ ] **Cible exacte** : Codex (CLI / application de bureau / extension VS Code) ou ChatGPT web (espace Business/Enterprise) ?
  - Les scripts Python et le MCP Playwright **s'exécutent sur le poste de l'utilisateur** : c'est le fonctionnement de Codex.
  - Dans ChatGPT web, un MCP local (Playwright) n'est pas accessible et l'exécution des scripts dépend de l'environnement d'exécution : **à tester**.
  - Diffusion interne dans un espace ChatGPT Enterprise (catalogue d'entreprise, politique d'installation) : **à vérifier avec l'administrateur de l'espace**.
- [ ] **Dépôt Git** : URL définitive (GitHub CGI ? GitLab interne ?), dépôt privé obligatoire si des gabarits CGI y sont déposés.
- [ ] **Propriétaire / auteur** affiché dans les manifestes (`author`, `developerName`) : actuellement « Projet Grand Angle ».
- [ ] **Politique d'installation** dans `.agents/plugins/marketplace.json` (`AVAILABLE` / `INSTALLED_BY_DEFAULT`).
- [ ] **Format des manifestes à revérifier** sur la doc officielle OpenAI (developers.openai.com est bloqué depuis ce poste ; la base s'appuie sur des sources secondaires) :
  - `.mcp.json` : présence ou non de l'enveloppe `"mcpServers"` ;
  - `policy.authentication` : `ON_INSTALL` ou `ON_FIRST_USE`.

## 2. Plugin `analyse-documentaire`

| Fichier | À compléter |
|---|---|
| `skills/comparaison-documents/scripts/compare_docx.py` · `compare_pdf.py` | Légende couleurs (vert = ajout, jaune = modification : à valider), nom d'auteur des bulles |
| `skills/comparaison-documents/reference/criteres-analyse.md` | Types de documents comparés, ce qui est « significatif », format de la synthèse |
| `skills/commentaires-word/reference/grille-relecture.md` | Grille de relecture, niveaux de criticité, nom d'auteur |
| `skills/commentaires-word/scripts/add_comments.py` | Nom d'auteur par défaut |

Évolutions possibles : comparaison des en-têtes/pieds de page, détection des changements de mise en forme, mode « suivi des modifications » Word natif.

## 3. Plugin `automatisation` (PSA Time) — le plus dépendant du métier

| Fichier | À compléter |
|---|---|
| `skills/validation-psa-time/reference/navigation-psa.md` | URL, mode d'authentification, parcours écran par écran, libellés exacts des boutons |
| `skills/validation-psa-time/reference/regles-controle.md` | **Règles de contrôle réelles** (les règles actuelles sont des exemples), seuils, exceptions |
| `skills/validation-psa-time/reference/modele-rapport.md` | Format du rapport attendu (destinataire, export Excel ?) |
| `.mcp.json` | Navigateur imposé (Edge par défaut), version de `@playwright/mcp` à figer |

Questions à trancher :
- [ ] L'IA doit-elle seulement **remonter** les points d'attention, ou aussi **valider** (avec confirmation) ? Actuellement : lecture seule par défaut, action seulement après accord explicite feuille par feuille.
- [ ] Accord de la DSI / sécurité pour piloter PSA Time par navigateur automatisé.
- [ ] Sous Windows, si le serveur MCP ne démarre pas, remplacer `"command": "npx"` par `"command": "cmd", "args": ["/c", "npx", ...]`.

## 4. Plugin `production`

| Fichier | À compléter |
|---|---|
| `skills/ppt-cgi/assets/gabarit-cgi.pptx` | **Déposer le gabarit PowerPoint officiel CGI** |
| `skills/ppt-cgi/config/layouts.json` | Noms des mises en page du gabarit et numéros (`idx`) des zones de texte |
| `skills/ppt-cgi/reference/charte-ppt.md` | Structure type, règles éditoriales, mentions obligatoires |
| `skills/word-cgi/assets/gabarit-cgi.docx` | **Déposer le gabarit Word officiel CGI** (avec balises `{{TITRE}}`…) |
| `skills/word-cgi/config/styles.json` | Noms des styles du gabarit (souvent en français : « Titre 1 »…) |
| `skills/word-cgi/reference/types-livrables.md` | Livrables types et leur structure |

Évolutions possibles : graphiques, tableaux et images dans les slides, mise en forme riche dans le Word.
