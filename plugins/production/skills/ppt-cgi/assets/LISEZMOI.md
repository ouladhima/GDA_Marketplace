# Gabarit PowerPoint CGI

> **TODO(métier)** : déposer ici le gabarit PowerPoint officiel CGI sous le nom **`gabarit-cgi.pptx`**.

- Si le gabarit est un `.potx`, l'ouvrir dans PowerPoint puis l'**enregistrer en `.pptx`** (python-pptx ne lit pas les `.potx`).
- Vérifier que la diffusion du gabarit dans un dépôt Git est autorisée (dépôt privé / interne).
- Ensuite, lancer `python ../scripts/generer_ppt.py --lister-layouts` et reporter les noms de layouts
  et les `idx` de placeholders dans `../config/layouts.json`.
