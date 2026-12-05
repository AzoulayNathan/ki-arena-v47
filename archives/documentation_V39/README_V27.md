# KI ARENA V27 — refonte jouable du pack V25

Lance sous Windows `LANCER_KI_ARENA_V27_WINDOWS.bat`, ou sur Linux/macOS `npm start` puis ouvre http://127.0.0.1:4173. Node.js 18+ requis, aucune installation npm.

- Six mangas et 3 136 personnages du V25, IDs conservés.
- 1 264 équipements du V25 + 151 Fruits du Démon One Piece (dont 1 source non confirmée, identifiée).
- 316 reliques du V25, templates de carte et finitions inchangés.
- 20 nouvelles opérations tactiques automatiques, 44 mots-clés effectivement utilisés sur les personnages.
- Cibles random parmi tous les ennemis vivants visibles, sauf ciblage explicite; 1 attaque normale par vivant et par round, capacités additionnelles bornées.
- Nouvelles attaques signature JoJo / Berserk et autres univers.
- 12 illustrations originales de personnages majeurs, 151 visuels de Fruits du Démon et 166 silhouettes originales de secours pour des fiches Berserk sans portrait fiable. **Les silhouettes ne représentent pas une apparence canonique.** Les milliers de portraits hérités de V25 ne sont pas tous vérifiés : voir `data/CATALOGUE_V27/AUDIT_VISUELS.csv`.
- Effets personnages : 1/2/3/4/5 selon Commun/Peu commun/Rare/Épique/Légendaire; équipements 1/1/2/2/3. Raretés d’équipement calibrées 33/27/21/15/4 séparément par manga/catégorie.

Note : les sources des mangas et leurs personnages restent soumis aux droits des ayants droit ; les illustrations nouvelles sont des interprétations. Les FDD ne sont pas tous individuellement vérifiés via source officielle et l’Akuma no Mi attribué à Imu est marqué provisoire. Une migration prudente du hash est tentée si tous les IDs sauvegardés existent encore ; sauvegarder une copie des parties précédentes reste indispensable. Des sauvegardes contenant des états intermédiaires particuliers peuvent rester incompatibles.

Nouveaux mécanismes : Poison, Hémorragie, Fracture, Camouflage, Rafale, Temps figé, Malédiction, Furie, Exécution, Sauvetage, Absorption, Dispersion, Ralliement, Ricochet, Rempart, Renaissance, Gravité, Présage, Contre-mesure, Contagion.

Tests : `npm test` ou `node --test tests/v27.test.mjs`.

## Vérifications réellement effectuées
- 9 tests automatisés (`npm test`) dont quota, 30 combats, ciblage aléatoire, ciblage de camouflage, chargement du catalogue et visual assets sélectionnés.
- 1 200 simulations de combat supplémentaires sans erreur de moteur, et 90 tests de power scaling extrêmes remportés par le groupe statistiquement supérieur.
- 595 imports JS relatifs contrôlés sans fichier manquant, 34 ressources référencées depuis `index.html` présentes.
- Serveur HTTP local testé sur les chemins HTML/JS/CSS/WEBP.
- Contrôle navigateur interactif non certifié : la navigation Chromium est bloquée dans l’environnement d’exécution.

## Limites de qualité
- Malgré la correction de portraits confirmés faux et des 154 fiches Berserk manquantes, la conformité visuelle de toutes les images du pack hérité n’est PAS certifiée.
- Certaines capacités des personnages secondaires sont des adaptations de gameplay, pas des techniques attestées.
- Les 151 fruits proviennent du référentiel V12 et comprennent une entrée incertaine (Imu) clairement étiquetée.
- Les valeurs de puissance globale et les interactions rares nécessitent encore du playtest humain au-delà des simulations automatisées.
