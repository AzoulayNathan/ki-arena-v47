# KI ARENA V44

Base : V43 (moteur V40/V42) + pipeline images V44 + polish combat/audio/QA.

**Sauvegardes inchangées** : `kiarena:v40:state` (run/profil) et `kiarena:personal-collection:v191` (collection). Ne pas renommer ces clés.

## Lancer le jeu

1. Double-cliquer `LANCER_KI_ARENA_V44_WINDOWS.bat`
2. Le navigateur ouvre **http://127.0.0.1:4444**
3. Ou en CLI : `npm start` / `npm run start:v44` (port `4444` via `scripts/local-server-v19.mjs`)

Prérequis : Node.js 18+ (recommandé) ou Python 3 (serveur HTTP de secours dans le `.bat`).

## Pipeline images

1. `LANCER_PIPELINE_IMAGES_V44_WINDOWS.bat` — plan → discover → auto-strong → ouvre la revue
2. Valider dans `data/REPORTS_V44/REVIEW_IMAGES.html`
3. Appliquer les validations : `APPLIQUER_IMAGES_VALIDEES_V44_WINDOWS.bat`

CLI équivalent :

```bash
python scripts/sources-art-v44.py --plan
python scripts/sources-art-v44.py --discover --search-fallback
python scripts/sources-art-v44.py --auto-strong --status
python scripts/sources-art-v44.py --review
```

## Commandes utiles

| Commande | Rôle |
|---|---|
| `npm start` | Serveur local port **4444** |
| `npm test` | Tests moteur V40 + assets V43 |
| `npm run simulate:v40` | Simulations clear-rate → `data/REPORTS_V44/sim-report.txt` |
| `npm run ui:report` | Rapport UI V43 |
| `npm run qa:v44` | Smoke Playwright (viewports desktop) |
| `npm run art:discover` | Scraping / découverte d’images V44 |

## Combat / audio (présentation)

- Pause / vitesse / skip : le curseur de combat ne saute plus d’événements au re-render.
- Toasts : dédoublonnage + fusion level-up / évolutions en fin de combat.
- Cues WebAudio légers (`menu` / `map` / `combat` / `boss` / `rest` + hit/heal/ko) — respectent **mute** (`settings.sound`) et **reduced motion**.
- Formules XP / leveling **non modifiées** (seuils victoires 2 / 5 / 9 / 14 — documentés dans les tests).

## Écarts restants (honnêtes)

- Objets : **1717 `ORIGINAL_DESIGNED`** (plaques de jeu dédiées, pas des stills officiels) + 8 `LOCAL_SUBJECT_REVIEWED`. `SOURCED_STRONG` uniquement après REVIEW → `approvals-v44.json` → apply.
- Discover wiki encore en cours / reprenable ; candidates à valider dans `REVIEW_IMAGES.html`.
- Portraits : 59 `NEEDS_REVIEW` dans `data/REPORTS_V44/portrait-audit-v44.json`.
- Audio = bips WebAudio synthétiques, pas une bande-son complète.
- Playwright smoke : 3 viewports jusqu’à la **map** (pas toute la matrice modes / combat long).
- Détail livraison : `data/REPORTS_V44/DELIVERY.md`.
