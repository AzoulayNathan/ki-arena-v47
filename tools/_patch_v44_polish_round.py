# -*- coding: utf-8 -*-
"""V44 polish: home/setup UI, draft mystery+zoom, stats labels, inspect→sac, V28 face, anims."""
from __future__ import annotations
import hashlib
import json
import re
import shutil
from pathlib import Path

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
V28 = Path(r"C:\Users\User\Downloads\KI_ARENA_V28_EXTRACT\KI_ARENA_V28")
REPORT = V44 / "data/REPORTS_V44"
REPORT.mkdir(parents=True, exist_ok=True)

app_path = V44 / "src/v40/app.js"
app = app_path.read_text(encoding="utf-8")
changes = []

def repl(old, new, label, count=1):
    global app
    if old not in app:
        print("MISS", label)
        return False
    app = app.replace(old, new, count)
    changes.append(label)
    print("OK", label)
    return True

# ---- 1) Home: remove Choisir un monde ----
repl(
    "${R()&&R().phase!=='end'?button('Reprendre','page','data-page=\"run\"','outline'):button('Choisir un monde','page','data-page=\"worlds\"','outline')}",
    "${R()&&R().phase!=='end'?button('Reprendre','page','data-page=\"run\"','outline'):''}",
    "home remove choisir monde",
)

# ---- 2) Setup: remove Mode réel + facts restrictions; keep unique difficulty ----
# Remove Mode réel line
repl(
    "${S.settings.seeded?`<label>Seed<input id=\"seed\" maxlength=\"80\" value=\"${esc(S.settings.seed)}\"></label>`:'<small>Mode réel : une nouvelle aventure à chaque départ.</small>'}",
    "${S.settings.seeded?`<label>Seed<input id=\"seed\" maxlength=\"80\" value=\"${esc(S.settings.seed)}\"></label>`:''}",
    "setup remove mode reel",
)
# Remove facts restrictions
repl(
    "<div class=\"facts\"><span>${icon('map')} 10 étapes par chapitre</span><span>${icon('collection')} 3 reliques actives maximum</span><span>${icon('heart')} +25 % PV après une victoire</span></div>",
    "",
    "setup remove facts",
)
# Simplify difficulty to one control (unique) — keep select but cleaner label
repl(
    "<label>Difficulté<select id=\"difficulty\"><option value=\"discovery\" ${S.settings.difficulty==='discovery'?'selected':''}>Découverte · pour explorer</option><option value=\"adventure\" ${S.settings.difficulty==='adventure'?'selected':''}>Aventure · équilibrée</option><option value=\"challenge\" ${S.settings.difficulty==='challenge'?'selected':''}>Défi · exigeante</option></select></label>",
    "<label>Difficulté<select id=\"difficulty\"><option value=\"adventure\" ${S.settings.difficulty==='adventure'||!['discovery','challenge'].includes(S.settings.difficulty)?'selected':''}>Standard</option><option value=\"discovery\" ${S.settings.difficulty==='discovery'?'selected':''}>Facile</option><option value=\"challenge\" ${S.settings.difficulty==='challenge'?'selected':''}>Difficile</option></select></label>",
    "setup difficulty unique labels",
)

# Also remove duplicate facts elsewhere if any (map/hud)
app2, n = re.subn(
    r"<span>\$\{icon\('map'\)\} 10 étapes par chapitre</span>",
    "",
    app,
)
app = app2
if n:
    changes.append(f"remove 10 etapes x{n}")
app2, n = re.subn(
    r"<span>\$\{icon\('collection'\)\} 3 reliques actives maximum</span>",
    "",
    app,
)
app = app2
if n:
    changes.append(f"remove 3 reliques x{n}")

# ---- 3) Draft: mystery V28 design + power/vitalité ----
# Mystery card markup in card()
old_mystery = """if(hidden)return `<div class="card mystery v30-mystery ${cls}" data-face="v30-tmpl33"><div class="mystery-orbit">${icon('star')}</div><span class="card-sigil">KI</span><strong>Le destin t’attend</strong><small>Carte mystère</small></div>`;"""
new_mystery = """if(hidden)return `<div class="v44-card-shell v28-mystery ${cls}" data-face="v28-mystery" role="img" aria-label="Carte mystère"><div class="v14-mystery-orbit" aria-hidden="true"><span>?</span></div><small>UN DESTIN INCONNU</small><strong>Le choix du mystère</strong><em>Il attend ta décision pour se révéler.</em></div>`;"""
# try curly apostrophe variants
if not repl(old_mystery, new_mystery, "mystery v28"):
    m = re.search(r"if\(hidden\)return `[^`]+`;", app)
    if m and "mystery" in m.group(0):
        app = app[: m.start()] + new_mystery + app[m.end() :]
        changes.append("mystery v28 regex")
        print("OK mystery v28 regex")
    else:
        print("MISS mystery")

# team power → attack total + vitalité HP
repl(
    "<div class=\"team-power\">${icon('sword')} Puissance <b>${r.units.reduce((n,u)=>n+E.power(u),0)}</b></div>",
    "<div class=\"team-power\"><span>${icon('sword')} Puissance <b>${r.units.reduce((n,u)=>n+(u.attack||0),0)}</b></span><span>${icon('heart')} Vitalité <b>${r.units.reduce((n,u)=>n+(u.hp||u.maxHp||0),0)}</b></span></div>",
    "draft power=atk vitalite=hp",
)

# details: remove Palier, puissance=atk, vitalité shown in stats already
old_details_meta = """<div class="detail-meta"><span>${icon('collection')} ${esc(roleLabel(h))}</span><span>${icon('star')} ${fx.length} effet${fx.length>1?'s':''}</span><span>${icon('sword')} ${h.category?`Palier ${h.tier||1}`:`Puissance ${power}`}</span></div>"""
new_details_meta = """<div class="detail-meta"><span>${icon('collection')} ${esc(roleLabel(h))}</span><span>${icon('star')} ${fx.length} effet${fx.length>1?'s':''}</span>${h.category?'':`<span>${icon('sword')} Puissance ${Math.round((unit?.attack??h.attack||0)*(finish==='gold'?1.1:1))}</span><span>${icon('heart')} Vitalité ${Math.round((unit?.maxHp??h.maxHp||0)*(finish==='gold'?1.1:1))}</span>`}</div>"""
repl(old_details_meta, new_details_meta, "details no palier power=atk")

# Remove unused power var if it breaks - details still computes power= - clean it
repl(
    "const fx=effectList(h),power=(h.attack||0)+(h.maxHp||0)+(h.speed||0);return",
    "const fx=effectList(h);return",
    "details drop power sum",
)

# ---- 4) Remove artCaption from inspect descriptions ----
repl(
    "${details(h,u,modal.finish)}${h.category?`<p class=\"subtle\">${esc(artCaption43(h))}</p>`:''}",
    "${details(h,u,modal.finish)}",
    "inspect remove artCaption",
)

# Strip ORIGINAL_DESIGNED etc captions from art.js (empty / neutral)
art_path = V44 / "src/v40/art.js"
art = art_path.read_text(encoding="utf-8")
art2 = re.sub(
    r"export const artCaption43=g=>\([^)]+\)\[artStatus43\(g\)\]\|\|'Illustration manquante\.';",
    "export const artCaption43=g=>'';",
    art,
    count=1,
)
if art2 == art:
    # multiline form
    art2 = re.sub(
        r"export const artCaption43=g=>\{[\s\S]*?\}\[artStatus43\(g\)\]\|\|'Illustration manquante\.';",
        "export const artCaption43=g=>'';",
        art,
        count=1,
    )
if "artCaption43=g=>''" in art2 or 'artCaption43=g=>""' in art2 or "artCaption43=g=>'';" in art2:
    art_path.write_text(art2, encoding="utf-8")
    changes.append("artCaption empty")
    print("OK artCaption empty")
else:
    # force replace block starting at export const artCaption43
    i = art.find("export const artCaption43")
    if i >= 0:
        j = art.find(";", i)
        art = art[:i] + "export const artCaption43=g=>'';" + art[j + 1 :]
        art_path.write_text(art, encoding="utf-8")
        changes.append("artCaption forced empty")
        print("OK artCaption forced")
    else:
        print("MISS artCaption")

# ---- 5) inventoryReturn on inspect close ----
if "inventoryReturn" not in app:
    app = app.replace(
        "let openingPacks=false;let modal=null",
        "let openingPacks=false;let inventoryReturn=false;let modal=null",
        1,
    )
    changes.append("inventoryReturn flag")
    print("OK inventoryReturn flag")

# When opening inspect from inventory
repl(
    "if(a==='inspect'){showInspect(el.dataset.id,el.dataset.finish);return}",
    "if(a==='inspect'){inventoryReturn=modal?.type==='inventory';showInspect(el.dataset.id,el.dataset.finish);return}",
    "inspect from inventory flag",
)
# Also inventory items may use inspect-unit / collection - handle inventory card clicks inside inventoryMarkup
# close returns to sac
repl(
    "if(a==='close'){modal=null;pendingEquip=null;render();return}",
    "if(a==='close'){if(inventoryReturn&&modal?.type==='inspect'){modal={type:'inventory'};inventoryReturn=false;pendingEquip=null;render();return}inventoryReturn=false;modal=null;pendingEquip=null;render();return}",
    "close back to inventory",
)
repl(
    "if(a==='modal-background'){modal=null;render();return}",
    "if(a==='modal-background'){if(inventoryReturn&&modal?.type==='inspect'){modal={type:'inventory'};inventoryReturn=false;render();return}inventoryReturn=false;modal=null;render();return}",
    "backdrop back to inventory",
)

# Escape key if any
if "Escape" in app and "inventoryReturn" in app:
    app2, n = re.subn(
        r"if\(e\.key==='Escape'&&modal\)\{modal=null;([^}]*)\}",
        r"if(e.key==='Escape'&&modal){if(inventoryReturn&&modal?.type==='inspect'){modal={type:'inventory'};inventoryReturn=false;\1}else{inventoryReturn=false;modal=null;\1}}",
        app,
        count=1,
    )
    if n:
        app = app2
        changes.append("escape inventoryReturn")

# ---- 6) paintBattle: update v21-hp ----
repl(
    "const life=el.querySelector('.card-stats b');if(life)life.innerHTML=icon('heart')+f.hp;",
    "const life=el.querySelector('.v21-hp')||el.querySelector('.card-stats b');if(life){if(life.classList.contains('v21-hp'))life.innerHTML='<i>♥</i>'+f.hp;else life.innerHTML=icon('heart')+f.hp}",
    "paintBattle v21-hp",
)

# duel power display
repl(
    "<b>Puissance : ${E.power(c.byId.get(id))}</b>",
    "<b>Puissance : ${c.byId.get(id).attack||0}</b>",
    "duel power=atk",
)

app_path.write_text(app, encoding="utf-8")
print("app.js changes", len(changes))

# ---- 7) cards.js: V28 structure + 7 rarities, no T-tier on gear ----
cards_path = V44 / "src/v21/cards.js"
# Keep V44 7-rarity version but fix equipment atk line (no T{tier})
cj = cards_path.read_text(encoding="utf-8")
cj2 = cj.replace(
    "const atk=equipment?(h.atk?'+'+h.atk+'%':h.tier?'T'+h.tier:'—'):Math.round((h.attack||0)*specialMul);",
    "const atk=equipment?(h.atk?'+'+h.atk+'%':h.shield?'—':'—'):Math.round((h.attack||0)*specialMul);",
)
# better: show atk% or em dash only
cj2 = cj.replace(
    "const atk=equipment?(h.atk?'+'+h.atk+'%':h.tier?'T'+h.tier:'—'):Math.round((h.attack||0)*specialMul);",
    "const atk=equipment?(h.atk?'+'+h.atk+'%':'—'):Math.round((h.attack||0)*specialMul);",
)
# FACE_DESIGN bump via comment at top
if "v28-readapt-v44" not in cj2:
    cj2 = "/* FACE_DESIGN=v28-readapt-v44-7r */\n" + cj2
cards_path.write_text(cj2, encoding="utf-8")
print("OK cards.js no tier glyph")

# Rebuild face bundle from V28 CSS lineage
import subprocess
# Copy V28 face CSS over V44 copies then rebuild bundle
for rel in [
    "src/v21/arcade.css",
    "src/v22/refonte.css",
    "src/v23/polish.css",
    "src/v24/polish.css",
]:
    src = V28 / rel
    dst = V44 / rel
    if src.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print("copied", rel)

# run existing bundle builder (points at V44 src which now has V28 files)
subprocess.check_call(["python", str(V44 / "tools/_build_v30_face_bundle.py")])
# rename comment inside bundle
bundle = V44 / "src/v44/v30-face-bundle.css"
bt = bundle.read_text(encoding="utf-8")
bundle.write_text(bt.replace("V30 face bundle", "V28 face bundle (readapt V44)"), encoding="utf-8")
# also ensure index still links it
idx = (V44 / "index.html").read_text(encoding="utf-8")
if "v30-face-bundle.css" not in idx:
    print("WARN index missing bundle")
else:
    print("index ok")

# ---- 8) CSS: draft dezoom, mystery, packs unframe, team-power, damage-float ----
css_path = V44 / "src/v44/cards.css"
css = css_path.read_text(encoding="utf-8")
extra = r"""

/* —— Round polish: draft dezoom, mystery V28, packs sans cadre lourd —— */
.draft-offers .offer{
  transform:none!important;
  border:1px solid transparent!important;
  box-shadow:none!important;
  background:transparent!important;
  padding:4px!important;
}
.draft-offers .offer.selected{
  transform:none!important;
  border-color:#eabb4188!important;
  box-shadow:0 0 0 2px #eabb4133!important;
  background:transparent!important;
}
.draft-offers .v21-face,
.draft-offers .v44-card-shell{
  transform:none!important;
  max-width:100%;
}
.draft-offers .v21-face:hover{
  transform:translateY(-2px)!important;
}
.draft-layout{
  align-items:start;
}
.draft-offers{
  grid-template-columns:repeat(auto-fit,minmax(140px,1fr))!important;
  gap:10px!important;
}
.team-power{
  display:flex!important;
  flex-direction:column!important;
  gap:4px!important;
}

/* Mystery V28 */
.v28-mystery{
  aspect-ratio:2/3;
  display:flex;
  flex-direction:column;
  align-items:center;
  justify-content:center;
  gap:8px;
  text-align:center;
  padding:16px 12px;
  border:4px solid #15202b;
  border-radius:15px;
  background:
    radial-gradient(circle at 50% 30%,#2a3a4a88,transparent 55%),
    linear-gradient(160deg,#1a2430,#0c1218 75%);
  color:#e8dcc8;
  box-shadow:1px 5px 0 #0a182739,0 12px 24px #0008;
}
.v28-mystery .v14-mystery-orbit{
  width:72px;height:72px;border-radius:50%;
  display:grid;place-items:center;
  border:2px dashed #c9b08999;
  font-size:2rem;font-weight:700;
  animation:mysterySpin 8s linear infinite;
}
.v28-mystery small{letter-spacing:.14em;opacity:.7;font-size:.68rem}
.v28-mystery strong{font-family:var(--ki-font-name,Georgia,serif);font-size:1rem}
.v28-mystery em{font-style:normal;opacity:.65;font-size:.78rem;max-width:16ch}
@keyframes mysterySpin{to{transform:rotate(360deg)}}

/* Packs: enlever cadres lourds */
.pack-choice{
  border:0!important;
  box-shadow:0 8px 18px #0005!important;
  background:transparent!important;
}
.pack-choice.selected{
  border:0!important;
  box-shadow:0 0 0 3px #f0c45a88, 0 12px 24px #0007!important;
  transform:translateY(-2px);
}
.pack-choice img{border-radius:14px}

/* Solo / battle compact faces stay readable */
.fighter .v21-face,
.battle-team .v21-face,
.pre-team .v21-face{
  transform:none!important;
}
.fighter.compact .v21-face,
.v44-card-shell.compact .v21-face{
  font-size:max(10px,.55rem);
}

/* Damage floaters on fighters */
.damage-float{
  position:absolute;left:50%;top:18%;
  transform:translate(-50%,0);
  font-weight:800;font-size:1.15rem;
  color:#ffe8e0;text-shadow:0 2px 0 #400,0 0 8px #c33;
  animation:damage-rise .9s ease-out forwards;
  pointer-events:none;z-index:20;
}
.damage-float.heal{color:#b8ffe0;text-shadow:0 2px 0 #043,0 0 8px #2a8}
.damage-float.shield{color:#cfe8ff}
.damage-float.crit{color:#ffe08a;font-size:1.35rem}
.fighter{position:relative}
.fighter.flash-heal{filter:brightness(1.35) saturate(1.2)}

/* Inspect: no crazy zoom */
.inspect-layout>div:first-child{
  max-width:280px;
  margin:0 auto;
}
.inspect-layout .v21-face{transform:none!important}

/* Setup: cleaner panel */
.setup-panel .facts:empty{display:none}
"""

if "Round polish: draft dezoom" not in css:
    css_path.write_text(css + extra, encoding="utf-8")
    print("OK css extras")
else:
    print("css extras already")

# Ensure game.css offer.selected doesn't zoom — override already in bridge
# Soften game.css transform if needed via higher specificity already done

(REPORT / "polish_round_changes.json").write_text(
    json.dumps({"changes": changes}, indent=2, ensure_ascii=False), encoding="utf-8"
)
print("DONE", len(changes), "changes")
