# KI ARENA V34 — correction des menus et du branchement réel

## Démarrer sous Windows
1. Décompresse entièrement le ZIP dans un **nouveau dossier** (ne le mélange pas avec V32/V33).
2. Double-clique `LANCER_KI_ARENA_V34_WINDOWS.bat`.
3. Ouvre http://127.0.0.1:4284 si la page ne s'ouvre pas seule.

Node.js 18+ requis. Le port 4284 évite de rouvrir l'ancien serveur V33 (port 4173). Ferme les anciens serveurs KI ARENA si tu en as lancé d'autres.

## Corrections
- Le composant de choix d'univers **réellement importé** (`src/v19/pages.js`) a été reconstruit ; la version précédente stylisait surtout `src/v17/pages.js`, qui n'était pas le composant actif.
- Les captures de maquettes derrière les vrais menus ont été retirées du chargement CSS.
- Navbar, hub de 16 modes, écran de sélection d'univers et panneaux des autres écrans harmonisés avec la direction bleu nuit / violet / or atténuée.
- Les 6 paysages, portraits de sélection et packs fermé/ouvert sont liés à leurs chemins réels.
- Solo map : 6 paysages et images de nœuds ; Mémoire/Intrus/Relais : visuels dédiés.
- Options d'origine du mode Solo : multi-univers, collection, seed, reprise et import préservées.
- Correction d'une dépendance circulaire des modules de reliques / médias.

## Contrôles
`npm test` : 43/43 tests de données et de structure passent, y compris 5 nouveaux contrôles V34.
52 WebP d'interface décodés et 12 chemins critiques servis en HTTP 200.
Détails : `data/REPORTS_V34/VALIDATION_V34.json`.

## Limites
Les navigations automatisées dans Chromium sont bloquées dans l'environnement de génération. L'intégration a été corrigée dans les sources et vérifiée statiquement/HTTP, mais elle n'a **pas été certifiée visuellement sur tous les écrans dans un navigateur**. Les milliers de portraits hérités n'ont pas été revus individuellement.
