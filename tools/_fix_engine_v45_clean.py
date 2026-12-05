# -*- coding: utf-8 -*-
from pathlib import Path
import re, subprocess

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
P = V44 / "_patch_v45_extract"
eng_p = V44 / "src/v40/engine.js"
eng = eng_p.read_text(encoding="utf-8")
pat = (P / "src/v40/engine.js").read_text(encoding="utf-8")

# Clean gear block from patch
start = pat.find("const GEAR_BOOSTS")
j = pat.find("function withGearStats")
depth = 0
started = False
k = j
while k < len(pat):
    if pat[k] == "{":
        depth += 1
        started = True
    elif pat[k] == "}":
        depth -= 1
        if started and depth == 0:
            k += 1
            break
    k += 1
clean = pat[start:k] + "\n\n"
# Ensure exports for gearBaseBoosts / gearBoostSummary stay
if "export function gearBaseBoosts" not in clean and "function gearBaseBoosts" in clean:
    clean = clean.replace("function gearBaseBoosts", "export function gearBaseBoosts", 1)
if "export function gearBoostSummary" not in clean and "function gearBoostSummary" in clean:
    clean = clean.replace("function gearBoostSummary", "export function gearBoostSummary", 1)

# Remove broken gear section from current eng: from stray ;} or const GEAR_BOOSTS until catalog
# First remove stray `;}` after minor()
eng = eng.replace("};\n;}\n\nconst GEAR_BOOSTS", "};\n\n__GEAR_PLACEHOLDER__\n\nconst GEAR_BOOSTS", 1)
# Remove from const GEAR_BOOSTS (first) through just before export function catalog
m = re.search(r"const GEAR_BOOSTS=\{[\s\S]*?(?=export function catalog)", eng)
if m:
    eng = eng[: m.start()] + clean + eng[m.end() :]
    print("replaced gear section")
elif "__GEAR_PLACEHOLDER__" in eng:
    # remove from placeholder through catalog
    m = re.search(r"__GEAR_PLACEHOLDER__[\s\S]*?(?=export function catalog)", eng)
    if m:
        eng = eng[: m.start()] + clean + eng[m.end() :]
        print("replaced via placeholder")
else:
    # remove duplicate broken pieces between minor closing and catalog
    m = re.search(r"(return \[\{key:h\.id\+':v40:talent'[\s\S]*?\}\];\n\})\s*[\s\S]*?(?=export function catalog)", eng)
    if m:
        eng = eng[: m.start()] + m.group(1) + "\n\n" + clean + eng[m.end() :]
        print("replaced after minor")
    else:
        print("FAILED to locate gear section")

# Deduplicate if gearBaseBoosts appears twice
while eng.count("export function gearBaseBoosts") > 1:
    i1 = eng.find("export function gearBaseBoosts")
    i2 = eng.find("export function gearBaseBoosts", i1 + 1)
    # remove second function body
    depth = 0
    started = False
    k = i2
    while k < len(eng):
        if eng[k] == "{":
            depth += 1
            started = True
        elif eng[k] == "}":
            depth -= 1
            if started and depth == 0:
                k += 1
                break
        k += 1
    eng = eng[:i2] + eng[k:]
    print("removed dup gearBaseBoosts")

# Wire catalog items/relics with withGearStats
old_items = "const items=c.items.map(g=>({...g,legacyRarity:g.rarity,rarity:g.rarity7,effects:g.effects.map(e=>({...e}))}));"
new_items = "const items=c.items.map(g=>withGearStats({...g,legacyRarity:g.rarity,rarity:g.rarity7,effects:g.effects.map(e=>({...e}))}));"
if old_items in eng:
    eng = eng.replace(old_items, new_items, 1)
    print("items withGearStats")
else:
    print("items line miss", "withGearStats" in eng[eng.find("const items") : eng.find("const items") + 200] if "const items" in eng else None)

# Fix equippedCard to apply atk/hp/speed percent boosts from gear
old_eq = "return {...h,attack:Math.round(u.attack*(1+gear.reduce((s,g)=>s+(g.atk||0)/100,0))),maxHp:Math.round(u.maxHp*(1+gear.reduce((s,g)=>s+(g.effect==='hp'?(g.shield||0)/100:0),0))),speed:u.speed,effects};"
new_eq = (
    "const atkB=gear.reduce((s,g)=>s+(g.atk||g.baseBoosts?.atk||0)/100,0),"
    "hpB=gear.reduce((s,g)=>s+(g.hp||g.baseBoosts?.hp||(g.effect==='hp'?(g.shield||0):0)||0)/100,0),"
    "spdB=gear.reduce((s,g)=>s+(g.speed||g.baseBoosts?.speed||0)/100,0);"
    "return {...h,attack:Math.round(u.attack*(1+atkB)),maxHp:Math.round(u.maxHp*(1+hpB)),speed:Math.round(u.speed*(1+spdB)),effects};"
)
if old_eq in eng:
    eng = eng.replace(old_eq, new_eq, 1)
    print("equippedCard boosts fixed")
else:
    # try find equippedCard return
    i = eng.find("export function equippedCard")
    print("equippedCard snip", eng[i : i + 500] if i >= 0 else "MISS")

# Keep heal 25 / relic binary
eng = eng.replace("amount:.35", "amount:.25")
eng = eng.replace("heal(r,.35)", "heal(r,.25)")

# Draft: ensure N-aware bands documented — tighten to use N via percentile already.
# Add comment + ensure encounter uses catalog N for centre scaling if missing.
# Verify draftOffers uses percentile (N-normalized)
if "h.percentile>=" in eng and "draftOffers" in eng:
    print("draft percentile OK")

# Ensure rewardOffers heal .25
relic = eng[eng.find("if(kind==='relic')") : eng.find("if(kind==='relic')") + 280]
print("relic snip", relic)

eng_p.write_text(eng, encoding="utf-8")
r = subprocess.run(["node", "--check", str(eng_p)], capture_output=True, text=True)
print("syntax", r.returncode, (r.stderr or "OK")[:400])

# Write clean gear for report
(V44 / "data/REPORTS_V44/_v45_gear_final.js").write_text(clean, encoding="utf-8")
