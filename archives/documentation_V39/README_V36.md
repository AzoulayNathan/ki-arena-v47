# KI ARENA V36 — Midnight Gold

## Lancer le jeu

Windows : `LANCER_KI_ARENA_V36_WINDOWS.bat` (Node.js >= 18). Le serveur utilise **127.0.0.1:4366** ; ferme les anciens serveurs KI ARENA si besoin.

Linux/Mac : ouvrir un terminal dans le dossier, `npm start`, puis `http://127.0.0.1:4173/` (sauf port PORT personnalisé).

Tests : `npm test`.

## Livré
- Style « 2a » sombre, moins fluo, reconfiguration du menu, du hub des 16 modes, du choix des six univers, du draft à 3 offres, de la collection, des packs, de la Solo Map et des écrans secondaires ; l'interface interagit avec les données et le routeur du jeu existant.
- Sept raretés sur personnages, armes, armures, outils, bonus et reliques : **25 / 21 / 17 / 14 / 11 / 8 / 4 %** par pool ; effets personnages **0 / 1 / 2 / 3 / 4 / 5 / 6** et équipements/reliques **1 / 1 / 2 / 2 / 3 / 3 / 4**. Épique **rouge/noir**, Divine **blanc ivoire**.
- Effets signatures précédents conservés, effets partagés compatibles avec le moteur, bonus de relique étendus ; raréfaction, récompenses de packs et affichage migrés avec coexistence des données héritées.
- ZIP autonome avec source, assets du jeu et éléments visuels validés, sans incorporer les maquettes comme fond d’écran.
- Captures de rendu statique de HTML/CSS et références graphiques dans `docs/`.

## QA réalisé
- `npm test` : **64 tests sur 64**.
- 4 867 images référencées sont **présentes et décodables**. 8 ressources critiques accessibles avec HTTP 200 au lancement du serveur.
- Listes par carte, doublons et rapport détaillé : `data/REPORTS_V36/`.

## Limites réelles — lire avant de qualifier de final
- **Navigation réelle écran par écran dans Chromium non validée** : l'environnement a bloqué l’accès du navigateur au serveur local. Les captures HTML/CSS statiques ne prouvent pas le fonctionnement interactif, l'absence de débordements sur mobile, ni que les transitions s'exécutent.
- Les maquettes cibles ne sont **pas reproduites pixel par pixel** et certains panels secondaire n'ont reçu qu'un habillage CSS, pas une reconstruction complète.
- **Les portraits ne sont pas tous certifiés canoniques** : 2 917 portraits hérités « REVIEW », 162 secours Berserk non canoniques et 20 groupes de doublons inter-identités à auditer. Existence du fichier ≠ bonne illustration.
- Ne pas déclarer la version « parfaite » ou « aucun bug » à la seule vue des tests automatisés.
