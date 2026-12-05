# KI ARENA V40

Refonte jouable du jeu local : six univers, treize activités, aventure solo, collection et packs. L’interface principale charge une seule feuille de styles et le moteur V40. Les anciennes sources servent à la compatibilité des données et aux règles de combat.

## Jouer sur Windows

1. Extraire entièrement le ZIP dans un dossier.
2. Double-cliquer sur `LANCER_KI_ARENA_V40_WINDOWS.bat`.
3. Garder la fenêtre du serveur ouverte. Le jeu s’ouvre sur **http://127.0.0.1:4400**.

Le lanceur utilise Node.js 18+ ou, à défaut, Python 3. Il ne faut installer aucun paquet pour jouer. Si aucun des deux n’est installé, installer Node.js puis relancer le fichier. Ne pas ouvrir directement `index.html` : les modules JavaScript nécessitent le serveur local.

Sur macOS/Linux : `sh LANCER_KI_ARENA_V40.sh`, puis ouvrir la même adresse. Pour le développement : `npm start` utilise le port 4173. Toujours revenir au même navigateur et au même port pour retrouver les sauvegardes. Une copie déplacée vers un autre port ne récupère pas automatiquement les données du précédent : exporter puis importer le JSON.

## Parcours solo

- Choisir un univers ou composer un mélange dans la préparation de l’expédition.
- Mode réel actif par défaut. Une seed peut être activée pour reproduire les tirages et les rencontres.
- Sept choix de départ : **cinq personnages de différentes identités, puis deux armes**. Les trois propositions contiennent une carte mystère. Après chaque choix, la carte gagnée apparaît en grand pendant environ 2,3 secondes.
- Suivre les routes éclairées sur une carte de dix étapes. Les destinations comprennent combats, élites, marchand, rencontres, repos et trésors. Le boss clôt le chapitre. Les six régions ont un décor distinct, puis le cycle continue avec des adversaires plus forts.
- Préparer cinq actifs et conserver les autres personnages en réserve. Le sac permet les échanges de places, l’attribution et le retrait des équipements, les consommables et trois reliques actives.
- Les équipements respectent l’univers de leur porteur. Les objets des alliés mis KO sont perdus avec eux. Le KO est définitif dans l’expédition.
- Les combats se résolvent automatiquement. Les cartes se déplacent réellement vers leur cible ; impacts, PV, boucliers, soins et KO sont visibles. Pause, vitesses 1/2/4/8 et fin immédiate sont disponibles. Le mouvement réduit du navigateur est respecté.
- Après victoire : récupération de 25 % des PV et trois choix successifs de butin. Chaque gain est enregistré avant la révélation.
- Niveaux 2, 3, 4 et 5 après 2, 5, 9 et 14 victoires. Chaque niveau ajoute 10 % aux statistiques. Les transformations autorisées restent dans la même identité et conservent niveau, victoires et finition.
- Après un boss, continuer ou terminer sur la victoire. Abandon et défaite ouvrent également un bilan conservé dans le profil. Le dernier combat peut être revu.

## Autres activités

Draft Budget, Duel libre, Arena Cup, Power Duel, Blind Rank, Paires du destin, Un visage de trop, Relais des signes, Enchères, Coupe multijoueur, Garder ou tenter et Préférences. Avec le solo, cela représente treize activités.

Les quatre modes entre amis se jouent **à deux à quatre personnes sur le même écran**. Il n’y a pas de serveur de multijoueur en ligne. L’exploration 2.5D reste dans les sources historiques et n’est plus proposée dans la navigation.

## Cartes et collection

Sept raretés : Commune 25 %, Peu commune 21 %, Rare 17 %, Super rare 14 %, Épique 11 %, Légendaire 8 %, Divine 4 %. Le catalogue utilise la méthode des plus grands restes par univers et par catégorie : les petits groupes peuvent différer d’un exemplaire des pourcentages théoriques.

Personnages : 1/1/2/3/4/5/6 capacités. Équipements : 1/1/2/2/3/3/4 capacités. Les communes ont un petit talent moins puissant que celui des peu communes. Les finitions noire et blanche sont cosmétiques ; la spéciale dorée apporte +10 % aux statistiques du personnage. Finition et rareté restent indépendantes.

La collection propose recherche, pagination, filtres d’univers/rareté/type/finition, exemplaires possédés et favoris, tris par rareté/nom/puissance/univers, panneau de détails et inspection. À faible largeur, toucher une carte ouvre directement l’inspection. L’atelier des réglages présente les vingt et une combinaisons de rareté et finition.

Chaque pack contient cinq cartes. Ouverture simple ou jusqu’à dix packs, révélation individuelle ou groupée, enregistrement avant animation et protection contre la double ouverture. Un pack de bienvenue est disponible. Le mode créateur, actif par défaut, permet d’en créer pour essayer la collection. Les autres packs sont obtenus à la fin des expéditions ayant au moins un combat.

## Sauvegardes

Sauvegarde automatique locale et copie de secours. Les réglages permettent d’exporter ou d’importer profil, expédition, collection, packs, préférences et résultats. Un import invalide est refusé avant modification des données. Faire un export avant de changer de navigateur, de port ou de machine.

La reprise V39 récupère une équipe compatible, ses statistiques et ses équipements sur une carte V40. Elle ne reproduit pas exactement l’ancienne géographie. Les personnages retirés du pool actif ne sont pas repris comme combattants ; leurs données originales restent dans les fichiers historiques. Les anciens exemplaires de collection indisponibles sont conservés dans `archivedCards` lors de la migration. Les cartes non révélées incompatibles sont remplacées, et leur identité initiale est gardée dans `archivedOriginalCards`.

## Périmètre visuel vérifié et limites

Le catalogue actif comprend **3 063 personnages/formes, 1 415 équipements et 310 reliques**, soit **4 788 cartes**. **73 entrées historiques sans portrait suffisamment fiable ont été exclues des nouveaux tirages**, avec la liste exacte dans `data/REPORTS_V40/CARTES_EN_QUARANTAINE.csv`. Les données brutes d’origine sont conservées.

Les nouveaux portraits proviennent des pages de personnages des six wikis, avec leurs sources dans les manifestes. Le contrôle automatique d’identité et une revue visuelle ciblée ne constituent pas une certification manuelle de chaque image. Certaines transformations partagent encore un portrait du personnage ; l’inspection le signale. Les images particulières contrôlées de plusieurs formes ont été conservées ou remplacées par une source dédiée. Les équipements utilisent seize familles d’illustrations originales de type d’objet ; ils n’ont pas tous une illustration canonique unique.

Les simulations mesurent la progression d’un robot simple. Elles ne prouvent pas un équilibrage compétitif de chaque carte ou une difficulté identique pour tous les joueurs. L’audio est synthétisé localement ; sa présence a été vérifiée techniquement, sans audit perceptif à l’oreille. Le responsive a été testé dans Chromium aux largeurs 320, 390, 768 et 1672 pixels ; pas de certification Safari/iOS ou de test tactile matériel.

## Contrôles et sources

- `npm test` : tests de comportements V40, sans installation de dépendances.
- `npm run simulate:v40` : campagnes automatisées jusqu’à la fin du premier chapitre.
- `npm run simulate:long` : objectif de trois chapitres terminés.
- `npm run check:assets` : contrôle des images effectives et du nombre de capacités des 4 788 cartes.
- `npm run export:catalog` : CSV du catalogue actif avec capacités et images.
- `data/REPORTS_V40` : rapports, preuves navigateur, campagnes détaillées, provenance, quarantaine et catalogue.
- `scripts/qa-browser-v40.cjs` : scénario navigateur reproductible avec Playwright installé séparément. Démarrer le serveur sur 4173 avant de le lancer.
- `archives/documentation_V39` : anciennes notices et lanceurs, hors parcours principal.

Le jeu fonctionne sans réseau après extraction et lancement du serveur local. Les univers et personnages appartiennent à leurs ayants droit ; le dossier contient les provenances des visuels tiers utilisés dans ce projet de fan.
