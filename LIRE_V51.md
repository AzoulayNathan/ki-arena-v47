# KI ARENA V51 — Full Art & Booster Studio

## Installation
1. Faire une copie de sauvegarde du dossier V50 fonctionnel.
2. Extraire cette archive à la racine du jeu (celle qui contient `index.html` et `src`), accepter les remplacements.
3. Relancer le lanceur V50 habituel. Le titre du jeu passe en V51.
4. Facultatif : `TESTER_V51.bat`. La galerie `APERCU_V51_CARTES_PACKS.html` s'ouvre indépendamment du serveur.

Ce patch cible V50, **pas** V45 seule. Il ne contient pas le jeu complet ni les anciens patchs de combat et de map. L'application V50 est conservée, sauf le rendu des cartes, la boutique, l'ouverture et les nouveaux choix d'édition. Le fichier moteur vient de la base Royal V47/V48, avec les modifications d'édition testées contre le module V50. Si tu as modifié localement `src/v40/app.js` ou `engine.js` depuis V50, conserver une sauvegarde et fusionner plutôt que remplacer.

## Cartes
- Sept raretés de base conservées : Commune, Peu commune, Rare, Super rare, Épique (rouge), Légendaire, Divine.
- 35 cadres SVG transparents (7 × 5), plus sobres, gemmes et bordures de la couleur du rang.
- Illustration occupant une zone de 78,4 à 98,7 % de la hauteur avant fondu et superposition.
- Nom sur l'illustration, typographie et couleur par rang, nom long ajusté, transformations en petit.
- Stats et sorts compacts, descriptions en inspection. Les effets ne sont pas supprimés.
- Noire, Blanche, Spéciale (gold), Ultimate, Infini. Le dragon est une gravure vectorielle sur le cadre divin ; les cadres sont des adaptations, pas des découpes de cartes entièrement peintes.
- Les portraits restent ceux du jeu. Aucun scraping supplémentaire.

## Boosters
- Six images extraites de la planche de boutique approuvée, isolées avec transparence. Ce sont des visuels différents par univers, pas six offres commerciales donnant des taux différents.
- Boutique de boosters acquis (pas d'achat payant ou de prix fictifs). Réserve, sélection d'univers, ouverture d'un ou jusqu'à dix boosters.
- Découpe par glissement horizontal, bouton accessible, animation de séparation et éventail, puis révélation.
- Passer ou Échap révèle immédiatement le lot déjà attribué. Tout révéler disponible ensuite.
- Conservation de l'ouverture atomique de chaque booster et des anciennes sauvegardes. Les anciens packs déjà générés ne sont pas reroulés.
- Nouveau dos mystère sans fuite sur l'identité.
- Sons de la V50 réutilisés ; aucun changement à la bande sonore de combat.

## Éditions et probabilités
Les cinq finitions sont indépendantes des sept raretés.
Tirage d'édition par carte pour les nouveaux boosters : Noire 44,5 %, Blanche 44,4 %, Spéciale 10 %, Ultimate 1 %, Infini 0,1 %.
Pour un personnage instancié par le moteur, multiplicateurs Spéciale +10 %, Ultimate +20 %, Infini +30 % par rapport à la base. Les boosts d'équipement conservent les anciens coefficients (blanche +4 %, spéciale +12 % sur le boost), Ultimate +20 %, Infini +30 %. Les anciens tirages solo et le mode de difficulté ne sont pas modifiés ; ce patch n'ajoute pas de transfert de la collection dans le run. Les exemplaires obtenus sont collectionnables.

## Validation
35/35 tests Node (V40, V45, V50, V51), dont 6 nouveaux. Validation du rendu HTML de 4 788 entrées, des 35 cadres, des 1 000 valeurs de tirage, de l'attribution idempotente et des événements de découpe/passage avec DOM simulé. Les 2 909 chemins distincts de portraits actifs existent dans les archives utilisées pour reconstruire les tests.
Chromium a bloqué la navigation locale avec ERR_BLOCKED_BY_ADMINISTRATOR. Pas de certification visuelle interactive ni test complet du jeu V50 en navigateur. La galerie est un aperçu autonome ; elle ne touche pas aux sauvegardes. Les sources V49 ne sont pas toutes disponibles dans les archives de reconstruction et sont attendues dans le dossier V50 installé.
