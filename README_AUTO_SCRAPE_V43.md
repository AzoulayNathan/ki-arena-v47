# KI ARENA V43 — lancement auto du scraping et de la validation

## 1) Lancer le scraping auto (Windows)
Double-cliquer `LANCER_SCRAPER_IMAGES_V43_WINDOWS.bat`.

Ce lanceur :
- vérifie Python 3,
- installe `pillow` et `requests` si besoin,
- prépare la file complète,
- lance la découverte sur tous les univers,
- génère `data/REPORTS_V43/REVIEW_IMAGES.html`.

## 2) Valider les images
Ouvrir `data/REPORTS_V43/REVIEW_IMAGES.html`, cocher les bonnes images, exporter `approvals-v43.json`.

## 3) Appliquer les images validées
Double-cliquer `APPLIQUER_IMAGES_VALIDEES_V43_WINDOWS.bat`, puis sélectionner le fichier `approvals-v43.json` quand il le demande.

## 4) Vérifier le jeu
Double-cliquer `VALIDER_V43_WINDOWS.bat`.

Ce lanceur :
- lance les tests,
- génère `data/REPORTS_V43/UI_REPORT_V43.md`,
- relance le serveur local pour contrôle manuel du draft, de la map et des cartes.

## Commandes manuelles
- `python scripts/sources-art-v43.py --plan`
- `python scripts/sources-art-v43.py --discover --search-fallback`
- `python scripts/sources-art-v43.py --apply approvals-v43.json`
- `npm test`
- `node scripts/ui-report-v43.mjs`

## Limite importante
Le scraping n'importe pas automatiquement des images distantes sans validation.
L'import final reste volontairement contrôlé pour éviter d'intégrer des images fausses, floues ou sans droits vérifiés.
