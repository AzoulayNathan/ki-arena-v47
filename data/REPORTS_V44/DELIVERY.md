# KI ARENA V44 — livraison

## Livré
- Socle extrait V43 → `KI_ARENA_V44`, auto-patch, port **4444**, saves `kiarena:v40:state` + collection `v191`.
- Pipeline art V44 : `sources-art-v44.py` (reprenable), dashboard filtrable `REVIEW_IMAGES.html`, lanceurs, `design-original-art-v44.py`, `audit-portraits-v44.py`.
- Statuts objets (après plates originales) : **ORIGINAL_DESIGNED 1717**, LOCAL_SUBJECT_REVIEWED 8. Plus d’atlas éditorial massif déclaré comme « validé ».
- Portraits : 3063 contrôlés → 59 `NEEDS_REVIEW` (aspect / trop petit) dans `portrait-audit-v44.json`.
- Skin cartes `src/v44/cards.css` (rouge/noir/ivoire) sur face `.card` tmpl33 ; `FACE_DESIGN=v20-cards-tmpl33-v44-art` ; finitions 45/45/10.
- Draft : reveal ~2.1s, anti multi-clic, 5 héros + 2 équipements.
- Map / menu / 13 modes : skin cohérent, `data-kind` nœuds, 78 assets modes + 6 mondes.
- Combat : hold cursor pause/vitesse, toast anti-spam, cues audio contextuels (mute / reduced motion).
- QA : `npm test` **24/24** ; `simulate:v40` OK ; Playwright **3/3** viewports → draft → **map** (`playwright-report.md`).

## Restant / honête
- Discover wiki encore en cours / partiel (candidates ~200+ groupes) : reprendre `LANCER_PIPELINE_IMAGES_V44_WINDOWS.bat` ou `--discover --search-fallback`, puis valider → `approvals-v44.json` → apply pour monter de vrais `SOURCED_STRONG`.
- `ORIGINAL_DESIGNED` = plaques de jeu dédiées, **pas** des stills officiels anime.
- Audio = bips WebAudio (pas de BGM complète).
- Smoke Playwright couvre home→worlds→modes→solo→draft→map ; pas toute la matrice modes/party/combat auto.
