# KI ARENA — Royal Cinema & Atlas Live (kit sur V47)

## Installation
Ce ZIP est un patch pour `KI_ARENA_V47_JEU_COMPLET.zip` (ou V45 + patch V47). Sauvegarder le dossier de jeu et exporter la sauvegarde dans le profil avant installation. Extraire ce ZIP à la racine du dossier V47 (au même niveau que index.html), accepter le remplacement des fichiers. Lancer `LANCER_KI_ARENA_V47.bat`. Ne pas remplacer un autre projet sans fusionner les éventuels changements locaux.

## Assets
- `assets/v48/frames/` : 21 cadres SVG transparents, 7 raretés x 3 finitions (black, white, gold = spéciale). Aucune valeur, aucun nom, aucun portrait incrusté.
- `assets/v48/frames-png/` : les mêmes cadres RGBA 640 x 920, exportés et contrôlés.
- `assets/v48/icons/` et `icons-png/` : 21 symboles illustrés par familles de capacités, statistiques et destinations.
- `assets/v48/maps/` : dix paysages sans UI (actes 1 à 9, acte 10 réutilisé pour tous les actes suivants), plus une découpe de la forteresse issue de la map de référence validée. Les dix paysages sont des assets existants de V47 réutilisés et recadrés, pas dix nouvelles illustrations identiques au style validé. Le manifeste donne leur origine.
- `references/` : concepts artistiques générés (cartes et progression). Certains comportent des boutons/chemins dessinés, des informations fictives ou des erreurs de rareté : **références uniquement, jamais utilisées pour tracer le parcours ni pour les statistiques**.
- `APERCUS/` : galeries HTML autonomes avec données réelles de la V47 pour les cartes et graphes déterministes du moteur pour la démonstration de map. L'aperçu map simule la navigation, sans déclencher de combat ni toucher la sauvegarde.

## Règles verrouillées
- Sept raretés, spéciale = finition et non huitième rareté. Commune argent/gris, peu commune vert, rare bleu, super rare violet, épique rouge, légendaire or, divine ivoire lumineux. La matière ne remplace pas la couleur de rareté.
- Nom, transformation, ATQ / PV / VIT et icônes de techniques restent à la même position. VIT plus petite. Pas de catégorie Personnage, ni KI/4, ni barre de chargement sur la face. Les descriptions sont au survol et dans l'inspection existante.
- Fenêtre d'image de 49 à 99 % de hauteur, panneaux moins opaques aux rangs élevés ; ornement progressif jusqu'au dragon vectoriel divin contenu dans le cadre. Les cadres sont une adaptation vectorielle, non une extraction exacte du métal sculpté des références générées.
- La map est composée en direct depuis `run.map`, `run.trail`, `run.step` et les destinations renvoyées par le moteur. Premier combat unique, puis trois options au premier embranchement ; les voies latérales suivantes respectent les contraintes de connectivité existantes. Le point actuel et le boss sont présents dans les deux vues. Les étapes passées ne sont pas rejouables. À l'étape 8 (index 7), approche animée de la forteresse. Le boss reste à l'étape 10 conformément au moteur existant ; aucune modification des stats, difficulté, progression, probabilités ou récompenses.
- Une carte de fond par acte, deux vues et dix états dynamiques par acte, au lieu de 100 images figées. Le décor 10 est réutilisé au-delà.

## Vérification
- `npm test` : 35 tests passés (dont le rendu des 4 788 cartes actives et les 21 variantes).
- 720 vérifications d'états de map (12 actes x 3 trajectoires x 10 étapes x 2 vues).
- `node scripts/ui-contract-v47.mjs` : 27 scénarios de génération de l'interface passés.
- 21 PNG de cadre : taille, canal alpha et transparence du centre vérifiés.
- Syntaxe JS des deux aperçus vérifiée. Le navigateur headless n'a pas produit de capture dans le délai imparti ; pas de certification visuelle interactive.

## Limites artistiques
Les concepts générés avec des routes incrustées ne sont pas utilisables directement en fond dynamique. Le décor maître sans UI au style strictement identique à la référence et ses neuf déclinaisons artistiques dédiées restent à produire. Les fonds réutilisés permettent de tester la vraie logique de map dès maintenant. Ce kit ne reprend pas le scraping des personnages/équipements, ni le sound design des packs : ces systèmes V47 restent inchangés.
