---
name: validation-psa-time
description: Contrôle les feuilles de temps dans PSA Time en pilotant un navigateur (MCP Playwright) et produit un rapport des points d'attention (heures anormales, imputations suspectes, absences non justifiées…). À utiliser quand l'utilisateur demande de vérifier, contrôler ou préparer la validation des feuilles de temps / CRA / timesheets PSA.
---

# Contrôle des feuilles de temps PSA Time

Le navigateur est piloté via le serveur MCP `playwright` fourni par ce plugin (outils `browser_navigate`, `browser_snapshot`, `browser_click`, `browser_take_screenshot`…).

## Règles de sécurité (non négociables)

1. **Lecture seule par défaut.** Ne jamais cliquer sur Valider, Approuver, Rejeter, Soumettre, Supprimer ou Enregistrer sans une confirmation explicite de l'utilisateur **pour chaque feuille concernée**.
2. **Jamais d'identifiants.** Ne jamais saisir d'identifiant, mot de passe ou code MFA. Si une authentification est demandée, s'arrêter et demander à l'utilisateur de se connecter lui-même dans la fenêtre du navigateur, puis attendre sa confirmation.
3. **Données personnelles.** Le rapport ne contient que ce qui est nécessaire au contrôle. Ne pas recopier de données hors du périmètre demandé.
4. En cas d'écran inattendu (erreur, page inconnue, pop-up), s'arrêter et décrire la situation à l'utilisateur plutôt que d'improviser.

## Procédure

1. **Ouvrir PSA Time** : `browser_navigate` vers l'URL de [reference/navigation-psa.md](reference/navigation-psa.md).
2. **Authentification** : si la page de connexion (SSO) s'affiche, demander à l'utilisateur de se connecter, puis reprendre avec `browser_snapshot`.
3. **Accéder à la liste des feuilles à valider** en suivant le parcours décrit dans `reference/navigation-psa.md`. Préciser avec l'utilisateur la période et le périmètre (équipe, projet) si non indiqués.
4. **Pour chaque feuille de temps** :
   - ouvrir le détail ;
   - relever : collaborateur, période, total d'heures, répartition par jour, codes projet / activité, absences, commentaires ;
   - appliquer chaque règle de [reference/regles-controle.md](reference/regles-controle.md).
   - Préférer `browser_snapshot` (texte structuré) aux captures d'écran ; faire une capture uniquement pour illustrer une anomalie.
5. **Produire le rapport** selon [reference/modele-rapport.md](reference/modele-rapport.md) : synthèse, puis tableau des points d'attention classés par criticité, puis liste des feuilles sans anomalie.
6. **Actions (optionnel)** : proposer à l'utilisateur les feuilles qui pourraient être validées. N'agir qu'après son accord explicite, feuille par feuille, et confirmer chaque action réalisée.
