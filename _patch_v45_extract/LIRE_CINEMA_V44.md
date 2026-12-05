# CINEMA 04 / V44 — patch unique sur KI ARENA V43

## Installation
1. Faire une copie de la racine `KI_ARENA_V40` provenant de `KI_ARENA_V43_JEU_UNIQUE.zip`. Le nom de dossier V40 est historique.
2. Extraire ce ZIP directement dans cette racine et accepter les remplacements. **Ne pas créer un dossier imbriqué**. Le ZIP n'est pas le jeu autonome : il nécessite V43.
3. Double-cliquer sur `LANCER_KI_ARENA_V44.bat`. Port 4400 et sauvegarde inchangés. Ne pas réappliquer le patch après des imports sans préserver `src/v44/approved-art.js` et `data/REPORTS_V44/approved-map.json`.
4. `GALERIE_CINEMA_04.html` permet d'examiner les 21 modèles avant/après installation.

## Acquisition
- `LANCER_SCRAPER_COMPLET_V44.bat` : Python 3, venv local, dépendances, recherche groupée sur six mondes et téléchargement du meilleur aperçu candidat par groupe. Le script reprend le cache. Les refus/limites des sources sont respectés.
- Ouvrir `data/REPORTS_V44/REVIEW_IMAGES.html` : vérifier la bonne identité (et transformation) ainsi que la permission d'utilisation ; exporter `approvals-v44.json`. Les fichiers publiés sur les wikis ne sont pas automatiquement libres.
- `APPLIQUER_IMAGES_V44.bat` : fournir le chemin de ce JSON. Redémarrer le jeu ; les nouvelles images approuvées sont utilisées pour portraits ET objets. Les images actuelles restent actives si aucune image n'a été approuvée.
- `data/REPORTS_V44/coverage.csv` : tous les IDs et statuts ; `audit-local.csv` : chemins, SHA-256 et doublons ; `original-art-queue.csv` : noms et brief des objets/reliques à illustrer.
- Les objets originaux n'ont pas forcément de visuel existant dans les mangas. Créer ou obtenir une illustration autorisée, puis ajouter au fichier d'approbation un enregistrement : `{"ids":["ID EXACT"],"local_path":"C:/chemin/image.png","identity_verified":true,"permission_verified":true,"rights":"Justification réelle","kind":"editorial_illustration"}`. Ne pas valider une source sans preuve.

## Commandes optionnelles (Windows, après le lancement initial)
```
.venv-art\Scripts\python.exe scripts\sources-art-v44.py --plan
.venv-art\Scripts\python.exe scripts\sources-art-v44.py --discover --world ONEPIECE --limit 10 --stage
.venv-art\Scripts\python.exe scripts\sources-art-v44.py --discover --search-fallback --stage
.venv-art\Scripts\python.exe scripts\sources-art-v44.py --discover --include-editorial --search-fallback
.venv-art\Scripts\python.exe scripts\sources-art-v44.py --stage --previews-per-group 3
.venv-art\Scripts\python.exe scripts\sources-art-v44.py --review
```
`--refresh` force la mise à jour des résultats ; à utiliser seulement si nécessaire. Pour Linux/macOS, `LANCER_SCRAPER_COMPLET_V44.sh`.

## Validation
`TESTER_V44.bat`, ou `npm test` et `.venv-art\Scripts\python.exe tests\test_art_v44.py`. Voir `RAPPORT_V44.md`. Les tests hors réseau sont réussis, mais l'accès Internet réel et le navigateur restent bloqués dans l'environnement de production de ce patch. Aucune promesse de couverture 100% des sources distantes.
