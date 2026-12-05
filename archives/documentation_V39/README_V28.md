# KI ARENA V28 — cartes, effets, statistiques et portraits ciblés

## Démarrer

1. Décompresser complètement le ZIP. Lancer `LANCER_KI_ARENA_V28_WINDOWS.bat` (Node.js 18+), ou `npm start` dans ce dossier puis ouvrir http://127.0.0.1:4173.
2. Tester une nouvelle partie. **Faire une copie de ses sauvegardes V25/V27 avant toute migration** : le hash du catalogue et les classements changent.
3. CSV : `data/CATALOGUE_V28/` (6 univers, personnages/armes/armures/outils/bonus/reliques séparés), plus `TOUTES_LES_CARTES_V28.csv`.
4. Audit : `data/REPORTS_V28/AUDIT_TECHNIQUE_V28.json`; lancer `npm test` ou `npm run audit:v28`.

## Contenu vraiment modifié

- 3 136 personnages, 1 415 équipements (dont 151 Fruits du Démon), 316 reliques, soit 4 867 cartes : identifiants hérités conservés.
- **Effets prioritaires** : 166 règles de signature, 194 cartes de personnages auxquelles elles s'appliquent directement, 19 opérations supplémentaires exécutées dans le moteur, et mécanismes partagés renforcés pour toutes les autres cartes. Total de **9699 effets** dans les CSV (dont reliques). Les effets sans signature explicite restent des adaptations éditoriales et ne sont pas certifiés fidèles au canon.
- Répartition des raretés recalculée par univers sur le total ATK+PV+VIT : 33 % communes, 27 % peu communes, 21 % rares, 15 % épiques, 4 % légendaires (plus grands restes). Personnages 1/2/3/4/5 effets ; équipement et reliques 1/1/2/2/3 effets.
- Statistiques normalisées sur les six univers : total maximum 1 750 par univers, spécialités ATK/PV/VIT préservées, 176 repères canon-informés de progression pour les formes principales. Une comparaison entre univers est un choix d'équilibrage du jeu, pas une affirmation sur la puissance absolue des œuvres.
- Images : 9 portraits originaux V28 pour des formes spécifiques (Law KROOM, Kid Assign, Nami Zeus, Giorno GER, Pucci C-Moon, Diavolo King Crimson, Killua Godspeed, Sasuke Rinnegan, Vegeta Ultra Ego), **avec priorité réelle dans le renderer**, plus les corrections V27 conservées. Le gabarit graphique des cartes est inchangé.
- Visuals : 4530 images héritées restent **non vérifiées individuellement** malgré l'existence des fichiers ; les silhouettes Berserk V27 restent des interprétations non canoniques. Les illustrations sont des fan arts originaux, ne remplacent pas des assets sous licence ou officiellement vérifiés.
- Les mots-clés partagés sont voulus (Bouclier, Provocation, Riposte, Poison, Entrave, Soin, etc.) ; les capacités signatures ne doivent pas devenir des bonus permanents incontrôlables.

## Règles des combats

Auto-battler : équipes et équipement en place ; effets de début de round ; ordre de vitesse ; une attaque normale par vivant et par round, sur une cible vivante aléatoire sauf effet ; dégâts, ripostes, statuts, KO ; round suivant. Aucun mana, main ou pioche. Les techniques restent limitées par des conditions et un nombre d'utilisations. 

## Vérifications effectuées

- 9 tests historiques + 5 tests V28 automatisés (nombre de cartes, quotas, puissance, identité des visuels, signatures, moteur).
- 1 200 combats aléatoires supplémentaires : aucune exception, aucune attaque normale contre un KO, une attaque normale maximale par personnage et par round.
- 300 combats à puissance comparable : durée moyenne 6.29 rounds, 90/90 confrontations de puissance extrême remportées par l'équipe la plus forte.
- **Limites** : test E2E visuel manuel dans un navigateur Windows non réalisé, perfection canonique individuelle des 4 867 cartes non prouvée ; les 4 530 assets hérités restent à valider une par une et le moteur complet contient d'autres modes historiques dont tous les chemins n'ont pas été exercés.

## Éléments non modifiés

Template des cartes, menu, progression roguelike, finitions noire/blanche/dorée, 6 univers et IDs des fiches. Les anciens fichiers V27 sont conservés pour vérification ; les CSV V28 sont les nouveaux exports de référence.
