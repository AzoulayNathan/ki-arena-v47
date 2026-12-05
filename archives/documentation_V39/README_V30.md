# KI ARENA V30 — relance visuelle + audit des six univers

## Installer / lancer
Décompresser l’archive ; sur Windows avec Node.js 18+, double-cliquer sur `LANCER_KI_ARENA_V30_WINDOWS.bat`.

## Conservé
Toutes les mécaniques, statistiques, équipements, cartes et sauvegardes de V29 sont préservés.

## Amélioré
- Home, choix de modes, draft et carte Solo hérités du polish V29.
- 16 portraits originaux et distincts ajoutés pour plusieurs personnages/transformations qui partageaient une image.
- Association explicite de 1 415 illustrations WebP existantes aux équipements (dont 151 Fruits du Démon).
- Réduction du recours aux pictogrammes SVG pour les objets munis d'une illustration.
- Index de visuels par univers et audit des doublons de la V29.
- Pas de suppression de personnage nommé « Todo » : ce nom n’est pas nécessairement un placeholder.

## Transparence qualité
Plusieurs milliers d’illustrations héritées sont non certifiées, et certaines sont manifestement hors sujet. La V30 répare le branchement visuel et quelques formes majeures, mais pas **toutes les mauvaises images** : consulter `data/REPORTS_V30/` pour les anomalies encore recensées. Ne pas présenter comme validation canonique exhaustive.

## Tests
`npm test` puis `npm run test:v30`. Un essai dans un navigateur réel est recommandé.

### Correction du lanceur Windows
Le lanceur ouvre bien `http://127.0.0.1:4173` — le serveur écoutait déjà sur ce port, alors que la V29 ouvrait 8080.
