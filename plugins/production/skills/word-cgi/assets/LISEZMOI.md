# Gabarit Word CGI

> **TODO(métier)** : déposer ici le gabarit Word officiel CGI sous le nom **`gabarit-cgi.docx`**.

- Si le gabarit est un `.dotx`, l'ouvrir dans Word puis l'**enregistrer en `.docx`** (python-docx ne lit pas les `.dotx`).
- Le gabarit peut contenir une page de garde avec des balises `{{TITRE}}`, `{{CLIENT}}`, `{{DATE}}`…
  que le script remplace (liste des balises à définir).
- Le contenu généré est ajouté **à la fin** du gabarit : laisser le corps du gabarit vide (hors page de garde / sommaire).
- Ensuite, lancer `python ../scripts/generer_word.py --lister-styles` et reporter les noms de styles dans `../config/styles.json`.
