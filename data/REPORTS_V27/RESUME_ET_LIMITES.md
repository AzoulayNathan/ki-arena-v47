# KI ARENA V27 — Contrôles de livraison

**Ce livrable est un correctif du jeu local V25 avec assets et source, pas une vérification encyclopédique de chaque forme.**

- Cartes : **4867** (3 136 personnages, 1 415 équipements dont 151 fruits du démon, 316 reliques).
- 6 univers ; template de cartes conservé ; nouvelles capacités automatiques et rares/finitions conservées.
- Personnages : 1/2/3/4/5 capacités par rareté ; équipements/reliques : 1/1/2/2/3.
- Ciblage aléatoire parmi ennemis vivants visibles, sauf règle spéciale, et élimination immédiate des KO.
- 9 tests Node passés, 1 200 simulations sans exception, 90/90 confrontations extrêmes gagnées par groupe statistiquement supérieur ; contrôles HTTP et imports statiques passés.
- Le navigateur graphique était bloqué par l’environnement : **aucune validation e2e UI dans le navigateur**.
- Visuels : {'FICHIER_PRESENT_CANON_NON_VERIFIE': 4539, 'ILLUSTRATION_ORIGINALE_V27': 328} ; 68 groupes d’images originales identiques (possiblement certains légitimes).
- 12 portraits de formes majeures originaux + 166 silhouettes Berserk d’interprétation non canonique + 151 Fruits du Démon illustrés originalement.
- **ATTENTION** : des milliers de visuels hérités de V25 restent seulement vérifiés comme fichiers présents, pas comme associations exactes personne/image. Plusieurs erreurs grossières ont été observées dans les sources.
- Personnages secondaires : effets parfois originaux KI ARENA, pas des techniques officiellement documentées.
- `Akuma no Mi` (Imu) est inclus depuis le référentiel utilisateur mais signalé source non confirmée et ne doit pas être annoncé comme un fruit canonique vérifié.
- Le mode d’accès reste `npm start` ou `LANCER_KI_ARENA_V27_WINDOWS.bat`, Node 18+ ; conserver une sauvegarde du jeu précédent avant toute migration de données.

Les CSV complets et les voies de remplacement se trouvent dans `data/CATALOGUE_V27`.
