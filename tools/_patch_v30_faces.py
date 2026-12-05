# -*- coding: utf-8 -*-
"""Restore V30 card faces + UI polish into KI ARENA V44."""
from __future__ import annotations
import hashlib
import json
import re
import shutil
from pathlib import Path

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
V30 = Path(r"C:\Users\User\Downloads\KI_ARENA_V30_EXTRACT\KI_ARENA_V30")
DL = Path(r"C:\Users\User\Downloads")
REPORT = V44 / "data" / "REPORTS_V44"
REPORT.mkdir(parents=True, exist_ok=True)

# ---- 1) Copy V30 face CSS lineage into V44 ----
CSS_COPY = [
    "src/v21/arcade.css",
    "src/v22/refonte.css",
    "src/v23/polish.css",
    "src/v24/polish.css",
    "src/v25/polish.css",
    "src/v27/polish.css",
    "src/v29/polish.css",
    "src/v30-ultimate/visual.css",
    "src/v19/polish.css",
    "src/v20/visual.css",
]
copied = []
for rel in CSS_COPY:
    src = V30 / rel
    dst = V44 / rel
    if not src.exists():
        print("MISS CSS", rel)
        continue
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    copied.append(rel)
print("copied css", len(copied))

# ---- 2) Bridge CSS: body-class free v21 faces + 7 rarities + UI ----
BRIDGE = r"""/* KI ARENA V44 — V30 face bridge + 7 rarities + draft/modes/packs UI */
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Cinzel:wght@600;700&family=Rajdhani:wght@500;600;700&display=swap');

:root{
  --rarity-common:#9aa3ad;
  --rarity-uncommon:#3ecf8e;
  --rarity-rare:#4aa3f0;
  --rarity-super_rare:#c45cff;
  --rarity-epic:#e0485a;
  --rarity-legendary:#f0c45a;
  --rarity-divine:#fff6e8;
  --finish-black:#121820;
  --finish-white:#f4f1ea;
  --finish-gold:#c9a227;
  --ki-font-card:"Rajdhani", "Segoe UI Semibold", sans-serif;
  --ki-font-name:"Cinzel", Georgia, serif;
  --ki-font-display:"Bebas Neue", "Arial Narrow", sans-serif;
}

/* Activate V30 selectors without requiring the old body class stack */
body{
  /* alias chain used by arcade/refonte/polish */
}
body.v44-app.v30-faces{
  /* marker */
}

/* Remap body.v*-app selectors → always-on under .v44-app */
"""

# Instead of rewriting all body selectors, add body classes in index and a compact face override.
BRIDGE = r"""/* KI ARENA V44 — V30 tmpl face + 7 rarities + UI */
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Cinzel:wght@600;700&family=Rajdhani:wght@500;600;700&display=swap');

:root{
  --rarity-common:#9aa3ad;
  --rarity-uncommon:#3ecf8e;
  --rarity-rare:#4aa3f0;
  --rarity-super_rare:#c45cff;
  --rarity-epic:#e0485a;
  --rarity-legendary:#f0c45a;
  --rarity-divine:#fff6e8;
  --ki-font-card:"Rajdhani","Segoe UI Semibold",sans-serif;
  --ki-font-name:"Cinzel",Georgia,serif;
  --ki-font-display:"Bebas Neue","Arial Narrow",sans-serif;
}

/* Ensure V30 face CSS applies: body already has class stack from index.html */

.v21-face{
  font-family:var(--ki-font-card)!important;
}
.v21-face .v21-card-copy>strong,
.v21-face .v21-card-top>b{
  font-family:var(--ki-font-name)!important;
}
.v21-face .v21-card-top>span{
  font-family:var(--ki-font-display)!important;
  letter-spacing:.06em;
}

/* 7-rarity colors (cumulative FX still come from v24 layers) */
.v21-face.rarity-common,.v21-face.rarity7-common{--rarity:var(--rarity-common)!important}
.v21-face.rarity-uncommon,.v21-face.rarity7-uncommon{--rarity:var(--rarity-uncommon)!important}
.v21-face.rarity-rare,.v21-face.rarity7-rare{--rarity:var(--rarity-rare)!important}
.v21-face.rarity-super_rare,.v21-face.rarity7-super_rare{
  --rarity:var(--rarity-super_rare)!important;
}
.v21-face.rarity-epic,.v21-face.rarity7-epic{--rarity:var(--rarity-epic)!important}
.v21-face.rarity-legendary,.v21-face.rarity7-legendary{--rarity:var(--rarity-legendary)!important}
.v21-face.rarity-divine,.v21-face.rarity7-divine{
  --rarity:var(--rarity-divine)!important;
  --frame:#d8c8a8!important;
}

/* Super rare — violet pulse (new) */
.v21-face.rarity-super_rare .v21-rarity-fx,
.v21-face.rarity7-super_rare .v21-rarity-fx{
  box-shadow:inset 0 0 18px #c45cff33,0 0 14px #c45cff22!important;
  background:radial-gradient(circle at 30% 20%,#c45cff28,transparent 55%)!important;
}
.v21-face.rarity-super_rare .v21-card-copy>strong,
.v21-face.rarity7-super_rare .v21-card-copy>strong{
  text-shadow:0 1px 0 #4a1a6a,0 0 10px #c45cff66!important;
  color:#f3e8ff!important;
}

/* Divine — ivory corona (new top tier) */
.v21-face.rarity-divine .v21-rarity-fx,
.v21-face.rarity7-divine .v21-rarity-fx{
  box-shadow:inset 0 0 28px #fff6e855,0 0 22px #fff6e833!important;
  background:
    radial-gradient(circle at 50% 15%,#fff8e866,transparent 45%),
    linear-gradient(145deg,#fff6e822,transparent 40%,transparent 60%,#e8d4a822)!important;
}
.v21-face.rarity-divine .v21-card-copy>strong,
.v21-face.rarity7-divine .v21-card-copy>strong{
  color:#fffaf0!important;
  text-shadow:0 1px 0 #8a7040,0 0 16px #fff6e888!important;
  letter-spacing:.02em;
}
.v21-face.rarity-divine .v21-card-top>span,
.v21-face.rarity7-divine .v21-card-top>span{
  color:#fff8e8!important;
  text-shadow:0 0 8px #fff6e8aa;
}

/* Finishes blanche / noire / dorée for ALL cards */
.v21-face.finish-black{--frame:#15202b!important}
.v21-face.finish-white{
  --frame:#f5f4ed!important;
  --copy:#102c3c!important;
}
.v21-face.finish-white .v21-card-copy>strong{color:#0e2430!important}
.v21-face.finish-gold{
  --frame:#c9a227!important;
  box-shadow:1px 5px 0 #5a401855,0 12px 28px #c9a22744,inset 0 0 18px #ffe08a33!important;
}
.v21-face.finish-gold .v21-reflection{
  background:linear-gradient(115deg,transparent 20%,#ffe9a855 45%,transparent 70%)!important;
  opacity:.85;
}

/* Make face fill offer / collection slots like old .card */
.offer .v21-face,
.pack-result .v21-face,
.collection-grid .v21-face,
.draft-offers .v21-face,
.battle-team .v21-face,
.card-hit .v21-face{
  width:100%!important;
  max-width:100%;
}
.card-hit{
  display:block;
  width:100%;
  padding:0;
  border:0;
  background:transparent;
  cursor:pointer;
}

/* Mystery face in V30 spirit */
.v21-face.v44-mystery,
.card.mystery.v30-mystery{
  display:grid;
  place-items:center;
  aspect-ratio:2/3;
  border:4px solid #15202b;
  border-radius:15px;
  background:linear-gradient(160deg,#1a2430,#0c1218 70%);
  color:#e8dcc8;
  text-align:center;
  gap:8px;
  padding:18px;
}
.v30-mystery .mystery-orbit{font-size:2rem;opacity:.7}
.v30-mystery .card-sigil{font-family:var(--ki-font-display);letter-spacing:.2em;opacity:.55}

/* —— Draft: centered pick, less fluff —— */
.draft-bottom{
  display:flex!important;
  justify-content:center!important;
  align-items:center!important;
  gap:12px!important;
  text-align:center!important;
}
.draft-bottom>span{display:none!important}
.draft-bottom .button.primary,
.draft-bottom button.primary{
  min-width:min(420px,92vw);
  margin:0 auto;
  font-size:1.15rem;
  padding:14px 28px;
}
.draft-details{display:none!important}
.draft-layout{
  grid-template-columns:220px 1fr!important;
}
.draft-offers{
  display:grid;
  grid-template-columns:repeat(auto-fit,minmax(160px,1fr));
  gap:14px;
  align-content:start;
}
.offer-inspect{display:none!important}

/* —— Modes: pick on top, Jouer big centered —— */
.mode-focus{
  display:flex!important;
  flex-direction:column!important;
  align-items:center!important;
  text-align:center!important;
  gap:16px!important;
  padding:22px 18px 28px!important;
}
.mode-focus .mode-focus-art{
  order:-2;
  width:min(720px,100%);
  aspect-ratio:21/9;
  border-radius:14px;
  background-size:cover;
  background-position:center;
}
.mode-focus>div:not(.mode-focus-art){
  order:-1;
  max-width:640px;
}
.mode-focus .button.primary,
.mode-focus button.primary{
  order:3;
  min-width:min(360px,90vw);
  font-size:1.35rem!important;
  padding:16px 36px!important;
  margin:8px auto 0!important;
  display:inline-flex!important;
  justify-content:center;
}
.mode-grid{order:0}

/* Worlds: Jouer / Explorer gros et centré ; sélection en haut */
.world-layout{
  display:flex!important;
  flex-direction:column!important;
  gap:18px!important;
}
.world-layout>.world-grid{
  order:-1;
}
.world-detail{
  order:2;
  display:flex!important;
  flex-direction:column!important;
  align-items:center!important;
  text-align:center!important;
  gap:14px!important;
}
.world-detail .world-landscape{
  width:min(900px,100%);
  max-height:280px;
  object-fit:cover;
  border-radius:14px;
}
.world-detail .world-description{
  max-width:640px;
  display:flex;
  flex-direction:column;
  align-items:center;
  gap:12px;
}
.world-detail .button.primary,
.world-detail button.primary,
.setup-panel .button.primary{
  min-width:min(360px,90vw);
  font-size:1.3rem!important;
  padding:16px 34px!important;
  margin:6px auto 0!important;
  display:inline-flex!important;
  justify-content:center;
}
.setup-layout{
  display:flex!important;
  flex-direction:column!important;
  gap:18px!important;
}
.setup-layout .world-grid{order:-1}
.setup-layout .setup-panel{
  order:2;
  text-align:center;
  display:flex;
  flex-direction:column;
  align-items:center;
}

/* —— Packs: V30 shelf look —— */
.pack-layout{
  display:grid;
  grid-template-columns:1.2fr .8fr;
  gap:18px;
}
.pack-choice{
  position:relative;
  overflow:hidden;
  border:3px solid #1a2a38;
  border-radius:16px;
  background:linear-gradient(165deg,#243444,#121a22);
  box-shadow:0 10px 22px #0006, inset 0 0 0 1px #ffffff14;
  transition:transform .15s ease, box-shadow .15s ease, border-color .15s;
}
.pack-choice img{
  width:100%;
  aspect-ratio:4/5;
  object-fit:cover;
  display:block;
  filter:saturate(1.05) contrast(1.04);
}
.pack-choice b,.pack-choice span{
  display:block;
  padding:6px 10px;
  text-align:center;
  font-family:var(--ki-font-card);
}
.pack-choice.selected{
  border-color:#f0c45a;
  box-shadow:0 0 0 2px #f0c45a66, 0 14px 28px #0008;
  transform:translateY(-3px);
}
.pack-spot{
  display:flex;
  flex-direction:column;
  align-items:center;
  justify-content:center;
  text-align:center;
  gap:12px;
  min-height:420px;
  border-radius:18px;
  background:
    linear-gradient(180deg,#0c1218cc,#0c1218ee),
    var(--scene) center/cover;
  border:3px solid #243444;
}
.pack-spot .big-pack{
  width:min(260px,70%);
  filter:drop-shadow(0 18px 24px #000a);
  animation:packFloat 3.2s ease-in-out infinite;
}
@keyframes packFloat{
  0%,100%{transform:translateY(0)}
  50%{transform:translateY(-10px)}
}
.pack-results-grid{
  display:grid;
  grid-template-columns:repeat(auto-fit,minmax(140px,1fr));
  gap:12px;
}
.pack-result-inner{
  aspect-ratio:2/3;
  transform-style:preserve-3d;
}
.pack-result .back{
  background:linear-gradient(160deg,#1c2a38,#0d141c);
  border:4px solid #15202b;
  border-radius:15px;
  display:grid;
  place-items:center;
  color:#e8dcc8;
  font-family:var(--ki-font-display);
  letter-spacing:.12em;
}

@media (max-width:900px){
  .draft-layout{grid-template-columns:1fr!important}
  .pack-layout{grid-template-columns:1fr}
  .team-panel{display:none}
}
"""

(V44 / "src/v44/cards.css").write_text(BRIDGE, encoding="utf-8")
print("wrote bridge cards.css")

# ---- 3) index.html: link V30 CSS + body classes ----
index = V44 / "index.html"
html = index.read_text(encoding="utf-8")
# body class stack matching V30 polish selectors
css_links = [
    "src/v19/polish.css",
    "src/v20/visual.css",
    "src/v21/arcade.css",
    "src/v22/refonte.css",
    "src/v23/polish.css",
    "src/v24/polish.css",
    "src/v25/polish.css",
    "src/v27/polish.css",
    "src/v29/polish.css",
    "src/v30-ultimate/visual.css",
    "src/v40/game.css",
    "src/v44/cards.css",
]
link_block = "".join(f'<link rel="stylesheet" href="{href}">' for href in css_links)
html2 = re.sub(
    r'<link rel="stylesheet" href="src/v40/game\.css">\s*<link rel="stylesheet" href="src/v44/cards\.css">',
    link_block,
    html,
    count=1,
)
if link_block not in html2:
    # fallback: replace head stylesheet section
    html2 = re.sub(
        r'(</title>)(.*?)(</head>)',
        lambda m: m.group(1) + link_block + m.group(3),
        html,
        count=1,
        flags=re.S,
    )
html2 = html2.replace("<body>", '<body class="v44-app v30-faces v24-app v22-app v21-app arena-v10 arena-v11">', 1)
html2 = html2.replace("<body ", '<body class="v44-app v30-faces v24-app v22-app v21-app arena-v10 arena-v11" ', 1) if 'class="v44-app' not in html2 else html2
# avoid double class if replace both fired
html2 = html2.replace(
    'class="v44-app v30-faces v24-app v22-app v21-app arena-v10 arena-v11" class="v44-app v30-faces v24-app v22-app v21-app arena-v10 arena-v11"',
    'class="v44-app v30-faces v24-app v22-app v21-app arena-v10 arena-v11"',
)
index.write_text(html2, encoding="utf-8")
print("updated index.html")

# ---- 4) Patch app.js: import + card() + draft/modes/worlds + hydrate ----
app_path = V44 / "src/v40/app.js"
app = app_path.read_text(encoding="utf-8")

IMPORT = "import {cardMarkup21,hydrateCards21} from '../v21/cards.js';\n"
if "cardMarkup21" not in app:
    # insert after first import block line
    app = IMPORT + app
    print("added import")
else:
    print("import already present")

NEW_CARD = r"""function card(h,{finish='black',unit=null,compact=false,inspect=true,hidden=false,cls=''}={}){if(!h)return '';if(hidden)return `<div class="card mystery v30-mystery ${cls}" data-face="v30-tmpl33"><div class="mystery-orbit">${icon('star')}</div><span class="card-sigil">KI</span><strong>Le destin t’attend</strong><small>Carte mystère</small></div>`;const gear=!!(h.category||h.params);const skin=['black','white','gold'].includes(finish)?finish:'black';const base={...h};if(unit){if(unit.attack!=null)base.attack=unit.attack;if(unit.hp!=null){base.maxHp=unit.hp;base.currentHp=unit.hp}if(unit.speed!=null)base.speed=unit.speed;if(unit.level)base._level=unit.level}const face=cardMarkup21(base,{seed:S.settings?.seed||'ARENA',skin,equipment:gear,statsResolved:!!unit});const wrapInspect=inspect?` data-action="inspect" data-id="${esc(h.id)}" data-finish="${skin}" role="button" tabindex="0" aria-label="Voir ${esc(h.name)}"`:'';const level=unit?.level?`<span class="card-level">Niv. ${unit.level}</span>`:'';return `<div class="v44-card-shell ${compact?'compact':''} ${cls}" data-face="v30-tmpl33"${wrapInspect}>${face}${level}</div>`}"""

# replace existing card function (until next \nfunction )
m = re.search(r"function card\(h,\{finish='black'[\s\S]*?\nfunction face\(", app)
if not m:
    m = re.search(r"function card\(h,\{finish='black'[\s\S]*?\nfunction ", app)
    if not m:
        raise SystemExit("card() not found")
    # need precise end
start = app.find("function card(h,{finish='black'")
end = app.find("\nfunction face(", start)
if end < 0:
    end = app.find("\nfunction shell(", start)
old_card = app[start:end]
app = app[:start] + NEW_CARD + "\n" + app[end:]
print("replaced card()", "old", len(old_card), "new", len(NEW_CARD))

# draft: centered pick, no fluff
OLD_DRAFT_BOTTOM = r"""<div class="draft-bottom panel"><span>${icon('collection')} Choix restants <b>${7-r.draftStep}</b></span><span>${r.draftStep<5?'Cinq identités distinctes pour ton équipe.':'Une arme peut être attribuée à un allié du même univers.'}</span>${button(icon('star')+' '+(o?.hidden?'Tenter le destin':'Choisir cette carte'),'draft-choose','','primary')}</div>"""
NEW_DRAFT_BOTTOM = r"""<div class="draft-bottom panel">${button(o?.hidden?'Tenter le destin':'Choisir','draft-choose','','primary')}</div>"""
if OLD_DRAFT_BOTTOM in app:
    app = app.replace(OLD_DRAFT_BOTTOM, NEW_DRAFT_BOTTOM)
    print("patched draft bottom")
else:
    # fuzzy
    app2, n = re.subn(
        r'<div class="draft-bottom panel">[\s\S]*?</div>`\}\nconst NODE=',
        '<div class="draft-bottom panel">${button(o?.hidden?\'Tenter le destin\':\'Choisir\',\'draft-choose\',\'\',\'primary\')}</div>`}\nconst NODE=',
        app,
        count=1,
    )
    app = app2
    print("draft fuzzy", n)

# remove offer-inspect small buttons from draft offers
app, n = re.subn(
    r'\$\{small\(of\.hidden\?\'Carte mystère\':\'Voir en grand\',\'offer-inspect\`,`data-index="\$\{i\}"`\)\}',
    "",
    app,
    count=1,
)
if n == 0:
    app, n = re.subn(
        r"\$\{small\(of\.hidden\?'Carte mystère':'Voir en grand','offer-inspect',`data-index=\"\$\{i\}\"`\)\}",
        "",
        app,
        count=1,
    )
print("removed offer-inspect", n)

# modes: Jouer already at end — ensure class for big button
OLD_MODES_BTN = """${button(icon('sword')+' Jouer','start-mode',`data-mode="${m[0]}"`,'primary')}</div>`"""
NEW_MODES_BTN = """${button('Jouer','start-mode',`data-mode="${m[0]}"`,'primary play-xl')}</div>`"""
if OLD_MODES_BTN in app:
    app = app.replace(OLD_MODES_BTN, NEW_MODES_BTN)
    print("patched modes button")
else:
    print("modes button pattern miss")

# worlds: explorer button
OLD_WORLD_BTN = """${button(icon('arrow')+' Explorer ce monde','page','data-page=\"modes\"','primary full')}</div></aside></div>`"""
NEW_WORLD_BTN = """${button('Jouer','page','data-page=\"modes\"','primary play-xl')}</div></aside></div>`"""
if OLD_WORLD_BTN in app:
    app = app.replace(OLD_WORLD_BTN, NEW_WORLD_BTN)
    print("patched worlds button")
else:
    # try without escapes
    app, n = re.subn(
        r"\$\{button\(icon\('arrow'\)\+' Explorer ce monde','page','data-page=\"modes\"','primary full'\)\}",
        "${button('Jouer','page','data-page=\"modes\"','primary play-xl')}",
        app,
        count=1,
    )
    print("worlds fuzzy", n)

# setup start button if present
app, n = re.subn(
    r"\$\{button\([^)]*start-run[^)]*\)\}",
    lambda m: m.group(0).replace("'primary'", "'primary play-xl'").replace('"primary"', '"primary play-xl"')
    if "play-xl" not in m.group(0)
    else m.group(0),
    app,
    count=1,
)
print("setup start", n)

# hydrate after render
if "hydrateCards21(" not in app:
    # find render function end pattern: root.innerHTML=...
    if "root.innerHTML=" in app:
        app, n = re.subn(
            r"(root\.innerHTML\s*=\s*[^;]+;)",
            r"\1 hydrateCards21(root);",
            app,
            count=1,
        )
        print("hydrate after innerHTML", n)
    else:
        print("WARN: no root.innerHTML")
else:
    print("hydrate already")

# FACE_DESIGN note in a comment near top after imports — optional bump in cards.js already
app_path.write_text(app, encoding="utf-8")
print("wrote app.js")

# ---- 5) Update card-spec rarity colors ----
spec_path = V44 / "src/v19/card-spec.js"
spec = spec_path.read_text(encoding="utf-8")
spec2 = re.sub(
    r"export const RARITY_COLORS=\{[^}]+\}",
    "export const RARITY_COLORS={common:'#9aa3ad',uncommon:'#3ecf8e',rare:'#4aa3f0',super_rare:'#c45cff',epic:'#e0485a',legendary:'#f0c45a',divine:'#fff6e8'}",
    spec,
    count=1,
)
# ensure RARITY_FX has 7 visual tiers for cumulative layers
if "constellations" not in spec2 and len(re.findall(r"\{id:", spec2.split("RARITY_FX")[1].split("];")[0])) < 7:
    spec2 = spec2.replace(
        "export const RARITY_FX=[\n  {id:'seal',label:'Sceaux d\\'encre'},\n  {id:'sparks',label:'Étincelles de ki'},\n  {id:'split',label:'Tranchant bipolaire'},\n  {id:'aurora',label:'Aurores runiques'},\n  {id:'embers',label:'Braises couronne'},\n  {id:'halo',label:'Halo nacré'},\n];",
        "export const RARITY_FX=[\n  {id:'seal',label:'Sceaux d\\'encre'},\n  {id:'sparks',label:'Étincelles de ki'},\n  {id:'split',label:'Tranchant bipolaire'},\n  {id:'aurora',label:'Aurores runiques'},\n  {id:'embers',label:'Braises couronne'},\n  {id:'halo',label:'Halo nacré'},\n  {id:'corona',label:'Couronne divine'},\n];",
    )
spec_path.write_text(spec2, encoding="utf-8")
print("updated card-spec colors")

# Fix cards.js layer count to use full cumulative rarity (1..level) like V30
cards_js = V44 / "src/v21/cards.js"
cj = cards_js.read_text(encoding="utf-8")
# Ensure level uses rarity7 index correctly and layers are cumulative
old_layers = "Array.from({length:Math.min(6,Math.max(0,level-1))+(special?1:0)},(_,i)=>'<i class=\"v24-rarity-layer layer-'+(i<Math.min(6,Math.max(0,level-1))?i+1:'special')+'\" aria-hidden=\"true\"></i>').join('')"
new_layers = "Array.from({length:Math.max(1,level)+(special?1:0)},(_,i)=>'<i class=\"v24-rarity-layer layer-'+(i<level?Math.min(i+1,7):'special')+'\" aria-hidden=\"true\"></i>').join('')"
if old_layers in cj:
    cj = cj.replace(old_layers, new_layers)
    print("fixed cumulative layers")
else:
    # try alternate
    cj2, n = re.subn(
        r"Array\.from\(\{length:Math\.min\(6,Math\.max\(0,level-1\)\)\+\(special\?1:0\)\}[\s\S]*?\.join\(''\)",
        new_layers,
        cj,
        count=1,
    )
    cj = cj2
    print("layers fuzzy", n)
# use visibleTier for rarity class (already does rarity7-)
cards_js.write_text(cj, encoding="utf-8")

print("DONE faces patch")
