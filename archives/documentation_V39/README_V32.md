# KI ARENA V32 — première passe globale d’images à partir du jeu V31

Cette version est **jouable**, mais la vérification canonique de 4 867 cartes **n’est pas terminée**. Elle ne doit pas être présentée comme une collection intégralement correcte.

## Changements réellement intégrés

- Sept portraits manifestement hors sujet remplacés par des illustrations originales : Aralé Norimaki, Dium, Cheadle Yorkshire, Baise, Knuckle Bine, Uvogin et Motoi.
- Portrait de Sale (JoJo) séparé de celui d’un homonyme Hunter × Hunter.
- Huit WebP 512×512 reliés dans `src/v32/portrait-fixes.js`, sans modifier les identifiants ni les mécaniques.
- Module `CONTROLE_VISUELS_V32.html` : explorateur filtrable des 4 867 cartes et du statut de leurs images.
- Rapports `data/REPORTS_V32/`, notamment les groupes de doublons à reprendre.

## Attention aux droits et à la précision

Les 8 nouveaux portraits sont des **interprétations originales non officielles**, basées sur des descriptions et références. Le rendu peut différer de l’œuvre. Les images existantes provenant de sources inconnues ne sont **pas présumées libres de droits**. Aucun scraping massif d’images tierces et aucune validation canonique exhaustive ne sont revendiqués.

## Lancer Windows

1. Extraire l’archive.
2. Exécuter `LANCER_KI_ARENA_V32_WINDOWS.bat` (Node.js 18+).
3. Ouvrir `http://127.0.0.1:4173`.
4. Le contrôle visuel est disponible à `http://127.0.0.1:4173/CONTROLE_VISUELS_V32.html`.

## Rapports et tests

`npm test` exécute les tests de non-régression et les tests dédiés V32.

## Contrôles techniques supplémentaires

Les 4 867 chemins effectifs ont été contrôlés par Pillow (WEBP, décodage valide, aucun chemin absent). Les 28 tests JavaScript passent. Le serveur répond sur la page d’accueil, le contrôle de cartes et les nouveaux fichiers WebP. La vérification automatisée des captures dans Chromium a expiré sans capture : le contrôle visuel interactif global n’est pas certifié.
