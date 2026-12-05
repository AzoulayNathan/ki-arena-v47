# -*- coding: utf-8 -*-
from pathlib import Path
import re, subprocess

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
P = V44 / "_patch_v45_extract"
eng_p = V44 / "src/v40/engine.js"
eng = eng_p.read_text(encoding="utf-8")
pat = (P / "src/v40/engine.js").read_text(encoding="utf-8")


def grab_const(src, name):
    m = re.search(rf"const {name}={{[\s\S]*?}};", src)
    return m.group(0) if m else ""


def grab_fn(src, name, exported=False):
    prefix = r"(?:export )?" if not exported else r"export "
    # multi-line brace match
    m = re.search(rf"{prefix}function {name}\(", src)
    if not m:
        m = re.search(rf"function {name}\(", src)
    if not m:
        return ""
    i = m.start()
    # find first {
    j = src.find("{", i)
    depth = 0
    k = j
    while k < len(src):
        if src[k] == "{":
            depth += 1
        elif src[k] == "}":
            depth -= 1
            if depth == 0:
                k += 1
                break
        k += 1
    body = src[i:k]
    if exported and not body.startswith("export"):
        body = "export " + body
    return body


clean_parts = [
    grab_const(pat, "GEAR_BOOSTS"),
    grab_const(pat, "GEAR_KEYWORDS"),
    grab_const(pat, "BOOST_EFFECT_WEIGHTS"),
    grab_fn(pat, "rarityIndex"),
    grab_fn(pat, "gearBaseBoosts", exported=True),
    grab_fn(pat, "gearBoostSummary", exported=True),
    grab_fn(pat, "withGearStats"),
]
clean = "\n".join(p for p in clean_parts if p) + "\n\n"
for i, p in enumerate(clean_parts):
    print(i, "len", len(p), "ok" if p else "MISS")
assert "OP_INFO" not in clean
assert "function minor" not in clean

# Remove stray ;} and ANY gear-related block before catalog, keep minor intact
eng = eng.replace("}\n;}\n", "}\n\n")
eng = eng.replace("}\n;}", "}\n")

# Remove from first const GEAR_BOOSTS to export function catalog
m = re.search(r"\nconst GEAR_BOOSTS=\{[\s\S]*?(?=export function catalog)", eng)
if m:
    eng = eng[: m.start()] + "\n\n" + clean + eng[m.end() :]
    print("swapped gear-only clean")
else:
    # insert before catalog
    if "gearBaseBoosts" in eng:
        # strip existing gear symbols
        eng = re.sub(r"\nconst GEAR_BOOSTS=\{[\s\S]*?export function catalog", "\nexport function catalog", eng, count=1)
    eng = eng.replace("export function catalog", clean + "export function catalog", 1)
    print("inserted gear-only")

# If rarityIndex now duplicated
if eng.count("function rarityIndex") > 1:
    # keep first (in gear block near catalog), remove earlier? gear is before catalog so second might be none
    # remove first original if any before GEAR_BOOSTS - actually gear block has the only one we want
    idxs = [m.start() for m in re.finditer(r"function rarityIndex", eng)]
    print("rarityIndex at", idxs)
    if len(idxs) > 1:
        # remove the one NOT inside gear section - remove first after catalog? keep gear one
        # remove second occurrence
        second = idxs[1]
        m = re.match(r"function rarityIndex\([^)]*\)\{[^}]+\}", eng[second:])
        if m:
            eng = eng[:second] + eng[second + m.end() :]
            print("removed extra rarityIndex")

# Ensure items withGearStats
if "withGearStats({" not in eng:
    eng = eng.replace(
        "const items=c.items.map(g=>({...g,legacyRarity:g.rarity,rarity:g.rarity7,effects:g.effects.map(e=>({...e}))}));",
        "const items=c.items.map(g=>withGearStats({...g,legacyRarity:g.rarity,rarity:g.rarity7,effects:g.effects.map(e=>({...e}))}));",
        1,
    )
    print("wired items")

# equippedCard
if "baseBoosts?.atk" not in eng:
    old = re.search(
        r"return \{\.\.\.h,attack:Math\.round\(u\.attack\*[\s\S]*?\},effects\};",
        eng,
    )
    if old:
        new_eq = (
            "const atkB=gear.reduce((s,g)=>s+(g.atk||g.baseBoosts?.atk||0)/100,0),"
            "hpB=gear.reduce((s,g)=>s+(g.hp||g.baseBoosts?.hp||0)/100,0),"
            "spdB=gear.reduce((s,g)=>s+(g.speed||g.baseBoosts?.speed||0)/100,0);"
            "return {...h,attack:Math.round(u.attack*(1+atkB)),maxHp:Math.round(u.maxHp*(1+hpB)),speed:Math.round(u.speed*(1+spdB)),effects};"
        )
        eng = eng[: old.start()] + new_eq + eng[old.end() :]
        print("equippedCard fixed")

eng = eng.replace("amount:.35", "amount:.25")
eng_p.write_text(eng, encoding="utf-8")
r = subprocess.run(["node", "--check", str(eng_p)], capture_output=True, text=True)
print("syntax", r.returncode, (r.stderr or "OK")[:400])
print("OP_INFO count", eng.count("const OP_INFO"), "gearBase", eng.count("gearBaseBoosts"), "minor", eng.count("function minor"))
