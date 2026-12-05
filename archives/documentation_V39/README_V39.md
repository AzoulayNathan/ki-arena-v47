# KI ARENA V39 — Réparation ciblée, version testable

Cette archive est autonome : décompressez et lancez `LANCER_KI_ARENA_V39_WINDOWS.bat` (Node.js 18+, port 4399), ou exécutez `npm start` et ouvrez l’URL affichée.

## Principales corrections

- **7 raretés** sur tout le catalogue : commune, peu commune, rare, super rare, épique, légendaire, divine, avec ratios 25/21/17/14/11/8/4.
- **Effets des personnages** : 1/1/2/3/4/5/6. Tous les communs ont désormais un effet mineur réellement exécuté à 55 % de force, au lieu de 0 effet.
- **Effets des équipements/reliques** : 1/1/2/2/3/3/4.
- **Design des cartes** : illustration plus dominante, moins de textes et de pictogrammes sur la face, animation de rareté renforcée (Épique rouge/noir, Divine ivoire). Les éditions noire, blanche et dorée conservent leurs traitements particuliers.
- **Draft principal V22** : trois offres, affichage correct des personnages du pool sélectionné, équipe, inspection d’une offre sans la choisir, panneau de détails synchronisé et choix mystère.
- **Révélations** : carte sélectionnée affichée au centre pendant environ 2,3 s ; file d’attente séquentielle lorsque plusieurs gains surviennent.
- **Combat** : animation native Web Animations d’attaque/impact, cadrage et mouvement plus visibles, rythme ajusté.
- **Solo** : références de catalogue réparées dans le draft, les marchands, l’inventaire et les récompenses ; routes et cibles plus lisibles.
- **Progression** : seuils de niveau 2, 5, 9, 14 victoires, niveau maximum 5 ; plus de transformation vers un autre personnage ; les gains de statistiques sont conservés.
- **Mode créateur** : actif par défaut, comme dans la V38 précédente.

## Validation

`npm test` : **81 tests réussis / 81** au moment de la livraison. Les tests incluent un draft complet, un combat simulé et des contrôles de budget de difficulté et de leveling.

Les aperçus dans `PREVIEWS_V39/` sont obtenus à partir des composants **HTML/CSS du jeu rendus isolément dans Chromium**. Ils ne constituent pas une preuve d’une session interactive complète de bout en bout.

**Limites honnêtes** : les correspondances canoniques des milliers de portraits n’ont pas été revues une par une ; des images héritées peuvent encore être erronées. Les 16 modes, la totalité des pages et les animations n’ont pas subi de QA exhaustive en navigateur dans cet environnement. Ceci est une V39 améliorée et testable, mais pas un jeu certifié 100 % sans défaut.

Voir `data/REPORTS_V39/VALIDATION_V39.json` pour le détail.
