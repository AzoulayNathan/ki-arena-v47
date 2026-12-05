# Validation KI ARENA V40

La V40 est une version jouable refondue, validée techniquement dans les conditions ci-dessous. Les limites de contenu et de validation restent explicites.

## Livré

| Périmètre | Réalisation |
|---|---|
| Blocages et catalogue | Bilan Berserk réparé, jeux mémoire sur le catalogue actuel, rareté active unique, une feuille CSS principale, versions et lanceurs clarifiés. |
| Visuels communs | Navigation, panneaux, sept raretés, trois finitions, grande révélation de carte, seize familles d’objets, provenance des portraits et quarantaine des références douteuses. |
| Solo | Préparation, sept choix, carte connectée, six décors de chapitres, équipement/réserve/reliques, combat animé, trois choix de butin, marchand, rencontres, repos, boss, continuation et bilan. |
| Activités | Treize activités réelles ; quatre modes locaux entre amis. Résultats et parties terminables vérifiés. |
| Collection et packs | Recherche, filtres, tris, favoris, possession par finition, inspection responsive, atelier, ouverture jusqu’à dix packs et cinquante révélations, anti-double ouverture. |
| Progression et reprise | Trois difficultés recalibrées, niveaux et transformations corrigés, export/import, sauvegarde de secours et migration V39 compatible. |

## Résultats

- **19 tests moteur réussis**, zéro échec.
- **75 contrôles navigateur principaux + 17 contrôles finaux**, zéro erreur JavaScript, ressource manquante ou débordement horizontal constaté.
- **945 campagnes automatisées** : 840 premiers chapitres et 105 parcours visant trois chapitres. Aucun blocage ou exception dans ces simulations.
- Largeurs contrôlées : **320, 390, 768 et 1672 pixels** dans Chromium.

Le scénario navigateur principal comporte un véritable démarrage solo, sept choix avec révélation visible, carte, combat dont le déplacement des cartes est mesuré, récompenses, abandon/bilan et export puis réimport. Les autres phases du solo sont aussi inspectées via des états préparés explicitement pour le test. Les parties de mini-jeux et de modes locaux vont au résultat. Les captures ne constituent pas une campagne humaine complète.

| Difficulté | Premiers chapitres terminés par le robot | Taux |
|---|---:|---:|
| Découverte | 276 / 280 | 98.6% |
| Aventure | 247 / 280 | 88.2% |
| Défi | 155 / 280 | 55.4% |

Sur trois chapitres en Aventure : **82 / 105** parcours terminés. Le robot choisit la première offre de départ, la route de gauche, puis les meilleures statistiques ou des soins et applique une gestion simple des achats et équipements. Ces taux ne prédisent pas la difficulté vécue par une personne.

## Contenu et réserves

**4 788 cartes actives : 3 063 personnages/formes, 1 415 équipements et 310 reliques.** Les raretés sont réparties sur ce catalogue assaini. Les reliques représentent environ 10 % du nombre de personnages de chaque univers, avec arrondi supérieur.

**73 entrées historiques sans portrait suffisamment fiable sont exclues des nouveaux tirages.** Leurs données sont conservées et listées dans `CARTES_EN_QUARANTAINE.csv`. Certains portraits restent partagés entre les formes d’un même personnage. Les illustrations d’équipements distinguent seize familles d’objets et ne sont pas toutes des représentations canoniques uniques.

Les sources des portraits sont tracées ; elles ont fait l’objet de contrôles automatiques d’identité, d’un filtrage des pages collectives et d’une revue visuelle ciblée. Cela ne vaut pas une certification manuelle intégrale de chaque portrait. Le classement de puissance et certains effets restent éditoriaux ; une validation compétitive de chaque carte et un panel humain de difficulté restent à faire.

Le son est produit localement et ses appels ont été contrôlés techniquement, sans audit perceptif à l’oreille. Le responsive n’a pas été certifié sur Safari/iOS ou sur du matériel tactile. Les améliorations clavier/focus/mouvement réduit ne constituent pas un audit WCAG exhaustif.

Le suivi des **93 constats V39** est dans `RESOLUTION_AUDIT_V39_V40.csv`. Les lignes qui demandent une vérification humaine ou un contenu plus spécifique restent marquées avec réserve.

## Pièces incluses

- `VALIDATION_V40.json` : synthèse structurée.
- `TESTS.log`, `BROWSER.json`, `BROWSER_FINAL.json` : résultats vérifiables.
- `CAMPAGNES.json`, `CAMPAGNES_TROIS_ACTES.json` : chaque run et son état final.
- `CATALOGUE_V40_COMPLET.csv` : catalogue actif, capacités et images.
- `PORTRAITS_EFFECTIFS.csv` et manifestes de récupération : provenance des visuels, y compris les entrées écartées.
- `previews` : captures de la version contrôlée.

Le serveur Node et les parcours ont été exécutés sous Linux avec Chromium. Le lanceur Windows a été préparé et relu, sans exécution sur un poste Windows réel.
