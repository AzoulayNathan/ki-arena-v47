# KI ARENA V37 — Correctif ciblé des cartes et du draft

**Attention : cette version n’est pas déclarée finale ni visuellement certifiée sur tous les menus.**

## Principales corrections

- Cartes personnages : proportions 2:3, portrait cadré, forme/nom/ATQ/PV/VIT lisibles, effet(s) visible(s), prise en charge des 7 raretés.
- Rareté Épique rouge/noir, Divine ivoire ; moins de reflets lumineux superposés au texte.
- Images : recherche de plusieurs portraits de secours avant l’affichage d’initiales ; trois erreurs manifestes remappées (dont Luffy Gear 5).
- Draft : 3 propositions réelles, layout responsive avec défilement horizontal sur petit écran.
- Collection : cartes plus grandes, navigation lisible, affichage de toutes les cartes s’il n’y a pas de cartes possédées.
- Corrections de dimensions d’illustrations sur équipements et packs.
- Effets : ne pas écraser ceux générés pour les 7 raretés avec l’ancien générateur 5 raretés.

## Lancer

Windows : `LANCER_KI_ARENA_V37_WINDOWS.bat` (port 4377). Node.js 18 minimum.

Linux / macOS : `PORT=4377 npm start`, puis `http://127.0.0.1:4377/`.

## Tests

`npm test` : 68 tests automatisés réussis. En outre, les composants *cartes* et *draft* ont été rendus dans Chromium à partir de leur véritable HTML/CSS (desktop et 390 px), **sans navigation interactive de l’application**. Copies d’écran sous `data/REPORTS_V37/`.

## Limites non résolues

- Fidélité des milliers de portraits hérités et animations des packs non certifiées ; voir `data/REPORTS_V37/VALIDATION_V37.json`.
- Les remplacements Roi Piccolo et Naruto Kurama sont **provisoires et d’une mauvaise forme** (mais éliminent une voiture et un logo).
- CSS historique encore fortement empilé. Les autres écrans n’ont pas été validés par navigation réelle.

Ce correctif est une base de réparation, pas une refonte garantie identique aux visuels approuvés.
