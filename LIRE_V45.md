# KI ARENA V45 — boosts équipements + pipeline scraper + template Cinema 06

## Contenu
- `src/v40/engine.js`  
  Ajoute des **boosts de base** sur les équipements : ATQ / PV / VIT selon rareté, catégorie, nom et effets.
- `tests/v45-gear.test.mjs`  
  Vérifie que les boosts existent et qu'ils s'appliquent bien en combat.
- `scripts/audit-effects-v45.mjs`  
  Génère un audit CSV de tous les objets : boosts + effets.
- `scripts/build-image-review-queue-v45.mjs`  
  Génère une file de revue pour les héros / objets / reliques.
- `scripts/sources-art-v45.py` + lanceurs BAT/SH  
  Pipeline de scrape / staging / revue / application pour finir les visuels manquants ou à revoir.
- `KI_ARENA_CINEMA_06.html`  
  Nouveau labo template : structure fixe, image plus immersive selon rareté, vitesse plus discrète.

## Ce qui change côté gameplay
Les équipements ne donnent plus seulement des effets. Ils peuvent maintenant aussi donner des boosts permanents :
- **armes** : surtout ATQ, parfois un peu VIT ou PV,
- **armures** : surtout PV,
- **outils** : profil hybride,
- **consommables** : pas de boost permanent.

Les boosts varient selon :
1. la catégorie,
2. la rareté,
3. certains mots-clés du nom,
4. les effets déjà présents sur l'objet,
5. les fruits du démon (petit all-round bonus supplémentaire).

## Commandes utiles
Depuis la racine du jeu :

```bash
node --test tests/v45-gear.test.mjs
node scripts/audit-effects-v45.mjs
node scripts/build-image-review-queue-v45.mjs
python scripts/sources-art-v45.py --discover --search-fallback --stage --review --world all --limit 6000
```

## Remarque scraper
Le scraper est prêt pour tourner automatiquement, mais son résultat réel dépendra de :
- l'accès réseau,
- les limitations des sites sources,
- la validation manuelle identité / droits si nécessaire.

