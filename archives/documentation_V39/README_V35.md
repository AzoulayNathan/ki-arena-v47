# KI ARENA V35 — EXPÉDITION 2.5D (prototype jouable)

## Démarrage

Windows : `LANCER_KI_ARENA_V35_WINDOWS.bat` (Node.js 18+ requis). Une nouvelle fenêtre de serveur s'ouvre sur le port **4355** puis le navigateur ouvre `/expedition/index.html`.

Autre système : `npm start` puis `http://127.0.0.1:4173/expedition/index.html`.

Depuis KI ARENA V34 : utiliser **Exploration** dans la barre de navigation ou la bannière du menu Modes.

## Fonctionnement validé

- Mode séparé : les modes historiques, sauvegardes et moteur auto-battle V34 demeurent disponibles.
- 6 univers ; conservation des **3 136 identifiants personnages** et des **1 415 équipements et 316 reliques** du catalogue.
- 7 paliers de rareté commune, peu commune, rare, super rare, épique, légendaire, divine avec proportions **25 / 21 / 17 / 14 / 11 / 8 / 4** (la proposition initiale 26+22+18+15+12+8+4 faisait 105 %).
- 0/1/2/3/4/5/6 capacités de personnages ; 1/1/2/2/3/3/4 effets pour équipements. Les effets de faible rareté peuvent être absents, les effets actifs ne sont disponibles que sur certaines cartes.
- Draft de 10 recrues avec au moins 2 recrues coûtant 1 ; main initiale de 3 cartes, puis +1/round ; main maximale 7.
- Or de combat : 1/1, puis 2/2… jusqu'à 10/10 ; 5 recrues sur le terrain, 1 attaque normale par recrue et par round ; attaques bonus et capacités de statut si présentes.
- Terrain de jeu généré par seed, déplacement au clavier (ZQSD/flèches), en cliquant sur les cases ou avec les boutons à l'écran ; E pour interagir.
- Huit régions/gardiens, Conseil de quatre maîtres et Champion, puis infini ; l'état des régions précédentes est conservé.
- PNJ récurrents, rival aux étapes 2/4/6/8, mini-quêtes, marchands, événements et rencontres sauvages ; les personnages sauvages peuvent rejoindre le deck après une victoire.
- **Mort permanente** : les recrues K.O. ne reviennent pas dans le deck après le combat.
- Sauvegarde locale isolée, indépendante des sauvegardes des autres modes.

## Effets et contenus

`expedition/catalog.js` : pont vers les 4 867 cartes existantes, raretés, coûts, compétences partagées et signatures adaptées.
`expedition/engine.js` : génération, quêtes, NPC, villes/portails, recrutement, combat, états et sauvegardes.
`expedition/app.js` + `expedition/expedition.css` : interface et canvas isométrique dessiné procéduralement.
`src/v25/catalog.js` : **champ de compatibilité `rarity7` dans le catalogue central des six univers** ; `src/v21/cards.js` affiche la nouvelle rareté sans changer les algorithmes historiques.

## Précisions et limites

Cette version est une **base jouable / tranche verticale élargie**, pas encore une production « 10/10 » équilibrée sur des dizaines d'heures. La progression jusqu'au Conseil et à l'infini passe les tests automatisés, mais les huit paliers n'ont pas tous été parcourus manuellement à la manette/au clavier. Le rival évolue en niveau mais ne construit pas encore une stratégie de contre-deck véritablement personnalisée. Les dialogues sont des arcs courts, pas un moteur narratif illimité.

Les nouveaux décors isométriques sont **dessinés dans le canvas**, sans reprendre les sprites de Pokémon. Les portraits des cartes sont ceux du catalogue V34 : **leur fidélité canonique n'est pas entièrement vérifiée**. Les sept niveaux de rareté sont présents dans le catalogue central et dans l'affichage ; les anciens moteurs de combat continuent d'utiliser leurs cinq raretés pour protéger l'équilibrage et les sauvegardes historiques (migration complète des mécaniques historiques à effectuer séparément).

## Tests

`npm test` ; la suite inclut les régressions V27 à V34 et les nouveaux tests de V35. Tests spécifiques : les quotas, coûts, voies praticables, draft, combat, mort permanente, retour arrière, PNJ, Conseil des Quatre et mode infini. La navigation native Chromium vers localhost a été bloquée dans l'environnement de construction ; une vérification alternative a exécuté les modules en navigateur et produit des captures sur les phases entrée/draft/monde/combat. Ces captures ne certifient pas un E2E complet du jeu extrait dans un navigateur ordinaire.
