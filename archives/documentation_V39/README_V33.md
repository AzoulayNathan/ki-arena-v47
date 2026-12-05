# KI ARENA V33 — Correctif réel d’intégration

**Lancement Windows** : `LANCER_KI_ARENA_V33_WINDOWS.bat` (Node.js 18+).
**Autres plateformes** : `npm start`, puis ouvrir `http://127.0.0.1:4173`.

### Corrections
- Navbar réellement reconstruite avec les actions d’origine : Accueil, Jouer, Modes, Arcade, Cartes, Multi, Packs, paramètres.
- Choix des mondes : six cartes interactives avec six vrais portraits liés au catalogue. Les cases à cocher et la sélection multi-manga fonctionnent selon la logique d'origine.
- Fonds de fausses maquettes d’interface retirés. Les paysages et les portraits sont de vrais assets séparés.
- Accueil conservé, sélection univers alimentée par les personnages existants.
- Mini-jeux, draft, map Solo, collection et packs conservent les mécaniques existantes.
- Packs : six illustrations fermées et six ouvertes, état distinct par univers.
- CSS responsive neuf, sans changer le template des cartes.

### Vérifications
`npm test` (38 tests): données, règles, chemins, images et liens de navigation.
Les tests automatisés ne garantissent pas un rendu pixel-par-pixel dans Chromium ; des portraits hérités sont encore à auditer individuellement.

### Si l’ancienne V32 s’affiche encore
Fermer l’ancien serveur Node, décompresser cette archive dans un nouveau dossier et lancer le .bat V33. Rafraîchir avec Ctrl+Maj+R.
