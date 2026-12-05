# KI ARENA V38 — Reprise V37, interface Midnight Gold et créateur par défaut

## Démarrer

Windows : `LANCER_KI_ARENA_V38_WINDOWS.bat` (Node.js >= 18 requis).
Navigateur : http://127.0.0.1:4388
macOS/Linux : `./LANCER_KI_ARENA_V38.sh`, puis ouvrir l'URL dans un navigateur.

## Modifications concrètes

- Mode créateur actif automatiquement au premier démarrage, accès rapide via le bouton étoile dans la navbar ; désactivation possible depuis le jeu.
- Dernière couche de CSS `src/v38/complete.css` chargée après toutes les anciennes pour redonner des proportions cohérentes aux composants actifs.
- Carte de personnage à proportions fixes 2:3, cadrage stable, nom et forme visibles, stats et badge d'effets suivant la rareté.
- Collection : cartes redimensionnées, panneaux lisibles, filtres contrastés, collection complète accessible via créateur.
- Draft : trois offres, actions et inspection, panneau de détails, mise en page ordinateur/mobile.
- Choix des modes : visuel propre dans la partie haute, textes et boutons dans un panneau distinct ; filtres et actions préservés.
- Hub, choix de mondes, packs, cartes Solo, équipements, parties arcade, combat : harmonisation navy/or tamisé, styles et animations conservés/améliorés.
- Raretés : commune, peu commune, rare, super rare, épique ROUGE/NOIR, légendaire OR, divine BLANC/IVOIRE.
- Numération des effets : 0–6 pour personnages, 1/1/2/2/3/3/4 pour équipements et reliques par rareté. Les tests les valident sur le catalogue.
- Tous les 4867 fichiers d'illustrations référencés sont présents et décodables.

## Vérification

- `npm test` : 74/74 tests Node réussis.
- Serveur sur port 4388 : HTTP 200 pour index, CSS, JS, images de menus et pack.
- Captures de vrais composants HTML/CSS dans `PREVIEWS_V38/`: accueil, modes, collection, draft desktop/mobile et 7 raretés.
- Voir `data/REPORTS_V38/VALIDATION_V38.json` et `AUDIT_TECHNIQUE_IMAGES_V38.csv`.

## Limites importantes

Ce n'est pas une validation complète « zéro bug ». Les aperçus ont été rendus depuis les vrais composants du jeu dans Chromium, mais isolément : la navigation interactive de bout en bout n'a pas pu être testée dans ce contexte. Les fichiers d'images existants ne garantissent pas des portraits corrects : des milliers d'images héritées restent non certifiées et 162 illustrations Berserk de secours ne sont pas canoniques. Les packs et combats restent à contrôler visuellement de bout en bout dans un navigateur sur ton PC.

Les cinq images de la direction artistique validée sont jointes dans `REFERENCES_VISUELLES_VALIDEES/` pour comparaison. Ne pas les utiliser comme captures de l'application.
