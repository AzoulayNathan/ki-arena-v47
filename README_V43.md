# KI ARENA V43 — refonte visuelle et pipeline images

Lancer `LANCER_KI_ARENA_V43_WINDOWS.bat` (port 4400, sauvegarde V40/V42 inchangée). La base est V42 ; le patch distinct V41 n'est pas fusionné. Node 18+ conseillé. Aucun service externe requis pour jouer.

## État réel des illustrations

- 1 725 objets/reliques : 1 725 chemins individuels, 1 724 contenus binaires différents. 8 cartes avec extraits locaux dont le sujet a été contrôlé (provenance/droits non confirmés), 1 566 compositions provisoires à partir d'un atlas partagé, 151 concepts procéduraux de fruits (non canoniques). Les compositions ne sont PAS des illustrations authentiques individuelles ; ne pas assimiler cette version à la livraison totale demandée.
- 78 compositions de modes (13 × 6 mondes), 6 nouveaux visuels de choix des mondes. Portraits et fonds existants réutilisés ; pas de création d'images de manga authentiques.
- Carte simplifiée : art davantage visible, effets résumés par icônes, détails accessibles à l'inspection, sept finitions progressives, noir/blanc/or conservés, mouvement réduit pris en charge.
- Les règles, les statistiques et les sauvegardes V42 restent inchangées. Aucun nouveau scraping distant n'a réussi (réseau bloqué dans l'environnement de travail). La navigation dans le navigateur automatisé est aussi bloquée ; les tests Node ne valident pas le rendu pixel par pixel.

## Récupération économique et contrôlée des images (sur un poste avec Internet)

Installer Python 3, puis `py -3 -m pip install pillow requests` (Linux/macOS : `python3` à la place de `py -3`). Depuis la racine :

```powershell
py -3 scripts/sources-art-v43.py --plan
py -3 scripts/sources-art-v43.py --discover --world ONEPIECE --limit 30
```

La première commande prépare toute la file sans requête réseau. La seconde teste une partie de One Piece ; enlever `--world` et `--limit` pour parcourir la file, ajouter `--search-fallback` si besoin (plus de requêtes). Les réponses sont mises en cache, la cadence limitée, et les hôtes qui bloquent les requêtes ne sont pas forcés. Ouvrir `data/REPORTS_V43/REVIEW_IMAGES.html` : examiner les images candidates, vérifier objet/version et droits d'usage, exporter `approvals-v43.json`. Puis :

```powershell
py -3 scripts/sources-art-v43.py --apply "C:\chemin\approvals-v43.json"
```

Le jeu lit directement le manifeste actualisé ; aucun changement de code nécessaire. Les sources identiques approuvées sont dédupliquées. Pour un objet original, fournir dans le JSON d'approbation un `local_path` (fichier image autorisé), `ids` (liste d'identifiants exacts), `identity_verified: true`, `permission_verified: true`, `rights` (justification réelle), `kind: "editorial_illustration"`. Ne pas cocher des droits non vérifiés. Les sources publiques ne confèrent pas automatiquement une licence de redistribution. L'importeur et les correspondances automatiques ne sont pas validés sur un réseau réel dans cette session.

Sources candidates : https://www.onepieceapi.com/ ; API MediaWiki des wikis des six univers (voir `WIKI` dans le script). Documentation : https://www.mediawiki.org/wiki/Extension:PageImages et https://www.mediawiki.org/wiki/API:Imageinfo.

## Rapports

`data/REPORTS_V43/object-art.json` : provenance et statut par carte. `source-queue.csv` : inventaire exhaustif et requêtes regroupées (1 709 groupes ; 952 cartes candidates wiki/API et 773 nécessitant une illustration éditoriale selon classification heuristique). `menu-art.json` : sources des visuels de navigation. `REVIEW_IMAGES.html` : aucune source externe collectée à la livraison. `npm test` : vérifications moteur et résolution des nouvelles images.

Validation effectuée : 24/24 tests Node réussis (21 moteur V42 + 3 nouveaux tests de couverture et provenance des images). Import local testé : une approbation acceptée, une approbation non vérifiée rejetée. Aucun test de récupération réseau concluant.
