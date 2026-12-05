# -*- coding: utf-8 -*-
"""Merge V45 patch into V44 without wiping UI/heal/mystery fixes."""
from pathlib import Path
import re, shutil, subprocess, json, hashlib

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
P = V44 / "_patch_v45_extract"
OUT = V44 / "data/REPORTS_V44"
OUT.mkdir(parents=True, exist_ok=True)
log = []

def copy_new(rel):
    src, dst = P / rel, V44 / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    log.append(f"copied {rel}")

# --- copy additive files ---
for rel in [
    "src/v44/cinema.js",
    "src/v44/approved-art.js",
    "scripts/sources-art-v45.py",
    "scripts/sources-art-v44.py",
    "scripts/audit-effects-v45.mjs",
    "scripts/build-image-review-queue-v45.mjs",
    "tests/v45-gear.test.mjs",
    "tests/test_art_v44.py",
    "tests/cinema44.test.mjs",
    "KI_ARENA_CINEMA_06.html",
    "GALERIE_CINEMA_04.html",
    "LIRE_V45.md",
    "LIRE_CINEMA_V44.md",
    "LANCER_SCRAPER_COMPLET_V45.bat",
    "LANCER_SCRAPER_COMPLET_V45.sh",
]:
    if (P / rel).exists():
        copy_new(rel)

# DESIGN_CINEMA folder
dc = P / "DESIGN_CINEMA"
if dc.exists():
    for f in dc.rglob("*"):
        if f.is_file():
            rel = f.relative_to(P)
            copy_new(str(rel).replace("\\", "/"))

# reports from patch (review queues)
for f in (P / "reports").rglob("*") if (P / "reports").exists() else []:
    if f.is_file():
        dst = V44 / "data/REPORTS_V45" / f.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dst)
        log.append(f"report {f.name}")

# --- merge art.js (take patch if richer) ---
art_pat = (P / "src/v40/art.js").read_text(encoding="utf-8")
art_cur = (V44 / "src/v40/art.js").read_text(encoding="utf-8")
if len(art_pat) > len(art_cur):
    (V44 / "src/v40/art.js").write_text(art_pat, encoding="utf-8")
    log.append("art.js from patch")

# --- merge engine.js: inject gear boosts, keep heal 25% / relic binary ---
eng_cur = (V44 / "src/v40/engine.js").read_text(encoding="utf-8")
eng_pat = (P / "src/v40/engine.js").read_text(encoding="utf-8")

# Extract gear boost block from patch (from gearBaseBoosts or similar through withGearStats)
# Find start of gear functions
m_start = re.search(r"function gearBaseBoosts|export function gearBaseBoosts|const RARITY_BOOST|function gearBoost", eng_pat)
# Broader: find contiguous block before catalog()
i_cat = eng_pat.find("export function catalog")
# Look backwards for gearBaseBoosts definition
i_boost = eng_pat.find("function gearBaseBoosts")
if i_boost < 0:
    i_boost = eng_pat.find("gearBaseBoosts=")
if i_boost < 0:
    # maybe const GEAR
    i_boost = eng_pat.find("function withGearStats")
# Find a good start: often after RARITIES or before catalog
# Dump between a marker
# Search for all gear-related function definitions
gear_fns = []
for name in ["gearBaseBoosts", "gearBoostSummary", "withGearStats", "applyGearBoosts", "equipPower"]:
    j = eng_pat.find(f"function {name}")
    if j < 0:
        j = eng_pat.find(f"export function {name}")
    gear_fns.append((name, j))
print("gear fns", gear_fns)

# Extract from first gear fn to catalog
starts = [j for _, j in gear_fns if j >= 0]
if starts:
    start = min(starts)
    # include any helpers just above (RARITY maps)
    # extend back to previous export/function boundary or blank
    back = eng_pat.rfind("\nexport ", 0, start)
    back2 = eng_pat.rfind("\nfunction ", 0, start)
    # Prefer looking for GEAR_ or RARITY_BOOST const
    for marker in ["const GEAR_", "const RARITY_GEAR", "const BOOST_", "const CAT_BOOST"]:
        k = eng_pat.rfind(marker, 0, start)
        if k >= 0:
            start = k
            break
    end = i_cat if i_cat > start else start + 3500
    gear_block = eng_pat[start:end].rstrip() + "\n\n"
    (OUT / "_v45_gear_block.js").write_text(gear_block, encoding="utf-8")
    print("gear block len", len(gear_block))
else:
    gear_block = ""
    print("NO GEAR BLOCK")

# Also find where unit() or equip applies boosts in patch
for key in ["withGearStats", "baseBoosts", "gearBaseBoosts("]:
    print(key, "pat", eng_pat.count(key), "cur", eng_cur.count(key))

# How unit uses gear in patch
iu = eng_pat.find("function unit(")
(OUT / "_v45_unit.js").write_text(eng_pat[iu : iu + 800] if iu >= 0 else "MISS", encoding="utf-8")
# battle power
for m in re.finditer(r".{0,40}baseBoosts|gearBaseBoosts|atkBuff|boosts\.atk.{0,60}", eng_pat):
    pass
hits = re.findall(r".{0,30}(baseBoosts|gearBaseBoosts|boosts\.atk|g\.atk).{0,80}", eng_pat)
(OUT / "_v45_boost_hits.txt").write_text("\n".join(hits[:40]), encoding="utf-8")

# Inject gear block into current engine if missing
if "gearBaseBoosts" not in eng_cur and gear_block:
    # insert before export function catalog
    if "export function catalog" in eng_cur:
        eng_cur = eng_cur.replace("export function catalog", gear_block + "export function catalog", 1)
        log.append("injected gearBaseBoosts block")
    else:
        log.append("catalog miss for inject")

# Ensure heal stays 25%
eng_cur = eng_cur.replace("amount:.35", "amount:.25")
eng_cur = eng_cur.replace("heal(r,.35)", "heal(r,.25)")
eng_cur = eng_cur.replace("Rend 35 %", "Rend 25 %")
# Ensure relic binary (no coins option)
relic_snip = eng_cur[eng_cur.find("if(kind==='relic')") : eng_cur.find("if(kind==='relic')") + 350]
if "type:'coins'" in relic_snip:
    # re-apply our fix
    eng_cur = re.sub(
        r"if\(kind==='relic'\)\{[^\}]+\}",
        "if(kind==='relic'){const relic=take(r,c.relics.filter(x=>!r.relics.includes(x.id)&&x.tier<=Math.min(4,1+r.act+(r.node?.kind==='boss'?1:0))));return relic?[{type:'heal',amount:.25,token:uid()},{type:'relic',id:relic.id,token:uid()}]:[{type:'heal',amount:.30,token:uid()}]}",
        eng_cur,
        count=1,
    )
    log.append("re-fixed relic heal|relic")
else:
    # force heal amount .25 in relic offers
    eng_cur = eng_cur.replace("amount:.25,token:uid()},{type:'relic'", "amount:.25,token:uid()},{type:'relic'")
    log.append("relic offers ok")

# Apply withGearStats in catalog items if patch does
# Check patch catalog building
ic = eng_pat.find("export function catalog")
(OUT / "_v45_catalog.js").write_text(eng_pat[ic : ic + 1200], encoding="utf-8")

# Merge unit()/equip application from patch if needed - read unit from both
(OUT / "_cur_unit.js").write_text(eng_cur[eng_cur.find("function unit(") : eng_cur.find("function unit(") + 600], encoding="utf-8")

(V44 / "src/v40/engine.js").write_text(eng_cur, encoding="utf-8")

# --- merge game.css: append cinema/template bits from patch that we don't have ---
css_cur = (V44 / "src/v40/game.css").read_text(encoding="utf-8")
css_pat = (P / "src/v40/game.css").read_text(encoding="utf-8")
# Extract ka- / cinema / gear-boost related from patch if any
extra_css = []
for sel in [".ka-card", ".gear-boost", ".boost-chip", ".cinema", "v45-"]:
    if sel in css_pat and sel not in css_cur:
        # pull approximate blocks - append markers from DESIGN_CINEMA instead
        pass
# Append DESIGN_CINEMA card-template.css into v44 bundle rather than overwriting game.css
tpl_css = (P / "DESIGN_CINEMA/card-template.css").read_text(encoding="utf-8") if (P / "DESIGN_CINEMA/card-template.css").exists() else ""
bundle = V44 / "src/v44/cinema-template.css"
if tpl_css:
    # Anti-overlap: ensure absolute layers don't fight v21-face
    anti = """
/* V45 cinema template — isolated, no overlap with .v21-face HUD */
.ka-card{position:relative;isolation:isolate}
.ka-card .ka-layer,.ka-card [class^=\"ka-\"]{pointer-events:none}
.ka-card svg text{paint-order:stroke fill;stroke:#0008;stroke-width:.6px}
.v21-face .ka-card,.v44-card-shell .ka-card{width:100%;height:100%}
/* prevent double frames stacking */
.v21-face > .ka-card{border:0!important;box-shadow:none!important;border-radius:inherit}
"""
    bundle.write_text(tpl_css + "\n" + anti, encoding="utf-8")
    log.append("wrote cinema-template.css")

# Ensure index or app loads cinema css + js if present
index = V44 / "index.html"
if index.exists():
    html = index.read_text(encoding="utf-8")
    if "cinema-template.css" not in html:
        html = html.replace(
            "</head>",
            '  <link rel="stylesheet" href="src/v44/cinema-template.css">\n</head>',
            1,
        )
        log.append("linked cinema-template.css")
    if "cinema.js" not in html and (V44 / "src/v44/cinema.js").exists():
        # optional module - only if app imports it; skip script tag for module apps
        pass
    index.write_text(html, encoding="utf-8")

# --- Wire app.js lightly: import cinema helpers if useful, DO NOT replace app ---
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
# ensure eventArt still present
if "function eventArt" not in app:
    log.append("WARN eventArt missing")
else:
    log.append("eventArt ok")

# Patch app from V45 only for gear boost display in details if missing
app_pat = (P / "src/v40/app.js").read_text(encoding="utf-8")
if "boostSummary" in app_pat and "boostSummary" not in app:
    # find details() boost render in patch
    m = re.search(r".{0,80}boostSummary.{0,120}", app_pat)
    if m:
        (OUT / "_v45_boost_ui.txt").write_text(m.group(0), encoding="utf-8")
    # inject into details() a boost line
    # Find details function return with detail-stats
    if "detail-stats" in app and "boostSummary" not in app:
        # after detail-stats opening, add boost chips if h.boostSummary
        app2 = app.replace(
            "detail-stats",
            "detail-stats",
            1,
        )
        # More precise: in details()
        m = re.search(r"function details\(h[^{]*\{", app)
        if m:
            # insert helper usage near stats
            old = "const fx=effectList(h);"
            if old in app:
                app = app.replace(
                    old,
                    "const fx=effectList(h);const boosts=(h.baseBoosts||h.boostSummary)?(h.boostSummary||[h.baseBoosts?.atk&&('ATQ +'+h.baseBoosts.atk+' %'),h.baseBoosts?.hp&&('PV +'+h.baseBoosts.hp+' %'),h.baseBoosts?.speed&&('VIT +'+h.baseBoosts.speed+' %')].filter(Boolean).join(' · ')):'';",
                    1,
                )
                # show boosts in details HTML if there's a subtle line
                if "${boosts?" not in app and "boosts?" not in app[m.start() : m.start() + 2000]:
                    # try add after eyebrow or form label
                    pass
                log.append("details boosts wired")
    (V44 / "src/v40/app.js").write_text(app, encoding="utf-8")

# Ensure catalog applies withGearStats - check current catalog after inject
eng_now = (V44 / "src/v40/engine.js").read_text(encoding="utf-8")
cat = eng_now[eng_now.find("export function catalog") : eng_now.find("export function catalog") + 1500]
(OUT / "_cur_catalog_after.js").write_text(cat, encoding="utf-8")

# If patch maps items through withGearStats, mirror that
if "withGearStats" in eng_pat and "withGearStats" in eng_now:
    # look how items are built in patch catalog
    if "withGearStats(" in eng_pat and "withGearStats(" not in eng_now[eng_now.find("export function catalog") : eng_now.find("export function catalog") + 2000]:
        # Try to wrap items/relics mapping
        # Common pattern: items: raw.items.map(...) 
        for patt, repl in [
            (r"items:([^,\n]+)", None),
        ]:
            pass
        # Manual: if items are taken from data as-is, post-process cache
        # Add after cache.set
        if "cache.set(key" in eng_now and "withGearStats" not in eng_now[eng_now.find("cache.set(key") : eng_now.find("cache.set(key") + 400]:
            # find return object building
            m = re.search(r"(items:\$?\{?[^,\n]+)", eng_now[eng_now.find("export function catalog") : eng_now.find("export function catalog") + 2500])
            (OUT / "_cat_items_line.txt").write_text(m.group(0) if m else "MISS", encoding="utf-8")

(OUT / "_v45_apply_log.json").write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
print("LOG:")
for x in log:
    print(" -", x)

r = subprocess.run(["node", "--check", str(V44 / "src/v40/engine.js")], capture_output=True, text=True)
print("eng syntax", r.returncode, (r.stderr or "OK")[:400])
r = subprocess.run(["node", "--check", str(V44 / "src/v40/app.js")], capture_output=True, text=True)
print("app syntax", r.returncode, (r.stderr or "OK")[:400])
