# Marketplace de plugins – Grand Angle

Marketplace de plugins **OpenAI (Codex / ChatGPT)** du projet Grand Angle. Chaque plugin regroupe des **skills** (`SKILL.md` + scripts) et, si besoin, des **serveurs MCP**.

| Plugin | Contenu | Type |
|---|---|---|
| `analyse-documentaire` | `comparaison-documents` : compare deux Word/PDF (ajouts en vert, modifications en jaune, suppressions en commentaires) | Skill + scripts Python |
| | `commentaires-word` : ajoute des commentaires (bulles) dans un Word | Skill + script Python |
| `automatisation` | `validation-psa-time` : contrôle des feuilles de temps PSA Time via navigateur, rapport des points d'attention | Skill + MCP Playwright |
| `production` | `ppt-cgi` : PowerPoint au format CGI | Skill + script Python |
| | `word-cgi` : document Word au format CGI | Skill + script Python |

## Installation (utilisateurs)

```bash
# 1. Ajouter la marketplace depuis le dépôt Git
codex plugin marketplace add <organisation>/<depot>            # GitHub
codex plugin marketplace add https://<serveur-git>/<depot>.git  # autre Git (GitLab interne…)

# 2. Installer un plugin
codex plugin add analyse-documentaire@grand-angle
codex plugin add automatisation@grand-angle
codex plugin add production@grand-angle
```

Ou depuis l'interface : commande `/plugins`, onglet de la marketplace « Grand Angle ».

Un collaborateur qui ouvre ce dépôt dans Codex voit aussi la marketplace automatiquement (fichier `.agents/plugins/marketplace.json`).

### Prérequis sur le poste

- **Python 3.10+** pour les skills documentaires : `pip install -r plugins/<plugin>/requirements.txt`
- **Node.js 18+** pour le MCP Playwright (plugin `automatisation`) ; le navigateur Edge est utilisé par défaut.

## Structure

```
.agents/plugins/marketplace.json      ← catalogue de la marketplace
plugins/
  <plugin>/
    .codex-plugin/plugin.json         ← manifeste du plugin (nom, version, skills, MCP, affichage)
    .mcp.json                         ← serveurs MCP (si le plugin en a)
    requirements.txt                  ← dépendances Python des scripts
    lib/                              ← code partagé entre les skills du plugin
    skills/<skill>/
      SKILL.md                        ← instructions lues par le modèle (name + description obligatoires)
      scripts/                        ← scripts exécutés par le modèle
      reference/                      ← règles métier, chartes (chargées à la demande)
      config/ · assets/               ← paramétrage, gabarits
```

## Ajouter un plugin ou un skill

1. Créer `plugins/<nouveau-plugin>/.codex-plugin/plugin.json` (copier un plugin existant).
2. Ajouter les skills dans `plugins/<nouveau-plugin>/skills/<nom-skill>/SKILL.md`. La `description` du frontmatter est déterminante : c'est elle qui déclenche le skill.
3. Déclarer le plugin dans `.agents/plugins/marketplace.json`.
4. Incrémenter `version` dans `plugin.json` à chaque évolution.

## Ce qui reste à compléter

Voir **[A_COMPLETER.md](A_COMPLETER.md)**. Tous les emplacements sont aussi marqués `TODO(métier)` dans les fichiers.
