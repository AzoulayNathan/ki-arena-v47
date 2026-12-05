# KI ARENA V31 — RELAUNCH

Version bâtie sur la V30, en conservant les **mécaniques de combat, les cartes, statistiques, identifiants et sauvegardes**.

## Réelle refonte des écrans

- Accueil : **nouvelle structure HTML** (`src/v15/home.js`), grand panneau de lancement, portrait du monde sélectionné, six tuiles illustrées, CTA jouable.
- Choix des modes : **nouvelle grille complète** (`src/v17/mode-carousel.js`), 16 modes et filtres Solo / Amis / Arcade / Collection, actions initiales préservées.
- Solo Map et draft : nouveau polissage (CSS `src/v31/relaunch.css`), aucune règle modifiée.
- Packs : six visuels distincts, et **six états ouverts réellement différents**. `src/v192/packs.js` utilise les images de chaque monde au lieu de l'ancien atlas 4 tranches. L'animation bascule vers la version ouverte avant de révéler les cartes.
- Les packs sont des **illustrations originales** de jeu, pas les illustrations officielles des franchises.

## Image audit, pas de fausse certification

- `data/REPORTS_V31/AUDIT_4867_IMAGES_V31.csv` : audit exhaustif de tous les chemins, fichiers et décodeurs.
- `data/REPORTS_V31/DOUBLONS_BINAIRES_V31.csv` : doublons **binaires** (certains légitimes).
- `data/REPORTS_V31/RECHERCHE_VISUELS_CANON_V31.csv` : une recherche source suggérée par personnage.
- `data/REPORTS_V31/BILAN_VERIFICATION_V31.json` : quantités, erreurs restantes et limites.
- `scripts/discover_images_v31.py` : recherche de candidats via API MediaWiki sur un PC connecté, à confirmer pour l'identité et les droits **avant** téléchargement / remplacement.

### Ce qui reste objectivement inachevé

L'existence d'un WebP ou un `PIL.verify()` réussi n'assure **aucune fidélité canonique**. Sept images hors sujet déjà confirmées restent à remplacer. Il reste également 162 portraits Berserk de secours non canoniques, et de nombreuses images héritées non vérifiées individuellement. Le scraping exhaustif de pages et l'import de milliers d'illustrations tierces **n'ont pas pu être effectués depuis cet environnement** : l'accès réseau depuis le processus de construction est indisponible, et la provenance / les droits des images nécessitent vérification.

## Windows

1. Décompresser toute l'archive, en conservant le dossier `KI_ARENA_V31`.
2. Installer Node.js 18+.
3. Lancer `LANCER_KI_ARENA_V31_WINDOWS.bat`.
4. Accéder à `http://127.0.0.1:4173` si le navigateur ne s'ouvre pas automatiquement.

## Tests

Depuis le dossier du jeu : `npm test`, puis `python scripts/audit_images_v31.py`.

**Le QA navigateur visuel automatisé n'a pas pu être achevé dans cet environnement.** Il reste nécessaire de tester sur PC à 390px, 768px et 1440px, et de confirmer le rendu des différents modes et de la carte Solo.
