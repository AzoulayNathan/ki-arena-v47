# -*- coding: utf-8 -*-
from pathlib import Path
import re, subprocess

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
P = V44 / "_patch_v45_extract"
eng_p = V44 / "src/v40/engine.js"
eng = eng_p.read_text(encoding="utf-8")
pat = (P / "src/v40/engine.js").read_text(encoding="utf-8")

# Remove duplicated OP_INFO / minor that came with bad inject
# Find second const OP_INFO and remove from GEAR_KEYWORDS block's accidental OP_INFO through minor function before gearBaseBoosts
# Strategy: remove everything between first GEAR_KEYWORDS and export function gearBaseBoosts that is NOT gear-related,
# OR simpler: remove from ";\nconst OP_INFO={" that appears AFTER GEAR_KEYWORDS until "function rarityIndex"

# Locate injected junk: after BOOST_EFFECT_WEIGHTS closing, there's duplicate OP_INFO
m = re.search(
    r"(const BOOST_EFFECT_WEIGHTS=\{[\s\S]*?\};)\s*const OP_INFO=\{[\s\S]*?function minor\([\s\S]*?return \[\{[\s\S]*?\}\];\s*\}\s*",
    eng,
)
if m:
    eng = eng[: m.start()] + m.group(1) + "\n" + eng[m.end() :]
    print("removed duplicate OP_INFO/minor after BOOST_EFFECT_WEIGHTS")
else:
    print("no OP_INFO after BOOST pattern")

# Ensure GEAR_BOOSTS exists - extract from patch
if "const GEAR_BOOSTS" not in eng and "GEAR_BOOSTS" in pat:
    m = re.search(r"const GEAR_BOOSTS=\{[\s\S]*?\};", pat)
    if m:
        # insert before gearBaseBoosts
        eng = eng.replace(
            "export function gearBaseBoosts",
            m.group(0) + "\nexport function gearBaseBoosts",
            1,
        )
        print("inserted GEAR_BOOSTS")
elif "GEAR_BOOSTS" not in eng:
    # from patch before gearBaseBoosts
    i = pat.find("const GEAR_BOOSTS")
    print("GEAR_BOOSTS in pat", i, "in eng", "GEAR_BOOSTS" in eng)

# Ensure rarityIndex exists once
print("rarityIndex count", eng.count("function rarityIndex"))
# If rarityIndex duplicated
idxs = [m.start() for m in re.finditer(r"function rarityIndex", eng)]
if len(idxs) > 1:
    # remove second
    # find second function body
    second = idxs[1]
    m = re.match(r"function rarityIndex\([^)]*\)\{[^}]+\}", eng[second:])
    if m:
        eng = eng[:second] + eng[second + m.end() :]
        print("removed dup rarityIndex")

# Extract clean gear-only from patch if still broken
if eng.count("const OP_INFO") > 1:
    # nuclear: remove all gear inject and redo clean
    # Remove from const GEAR_KEYWORDS through withGearStats function
    eng2 = re.sub(
        r"const GEAR_KEYWORDS=\{[\s\S]*?function withGearStats\([^)]*\)\{[^}]+\}\s*",
        "",
        eng,
        count=1,
    )
    eng = eng2
    print("stripped messy gear block")

# Clean inject from patch precisely
# Find GEAR_BOOSTS and GEAR_KEYWORDS in patch
block_parts = []
for name in ["const GEAR_BOOSTS", "const GEAR_KEYWORDS", "const BOOST_EFFECT_WEIGHTS"]:
    m = re.search(rf"{name}={{[\s\S]*?}};", pat)
    if m:
        block_parts.append(m.group(0))
        print("got", name)
# functions
for name in ["rarityIndex", "gearBaseBoosts", "gearBoostSummary", "withGearStats"]:
    # gearBaseBoosts is export function
    m = re.search(rf"(?:export )?function {name}\([^)]*\)\{{[\s\S]*?\n\}}", pat)
    # simpler line-based for short fns
    if not m and name == "rarityIndex":
        m = re.search(r"function rarityIndex\([^)]*\)\{[^}]+\}", pat)
    if not m and name == "withGearStats":
        m = re.search(r"function withGearStats\([^)]*\)\{[^}]+\}", pat)
    if not m and name == "gearBoostSummary":
        m = re.search(r"export function gearBoostSummary\([^)]*\)\{[^}]+\}", pat)
    if not m and name == "gearBaseBoosts":
        # multi-line function
        i = pat.find("export function gearBaseBoosts")
        if i < 0:
            i = pat.find("function gearBaseBoosts")
        if i >= 0:
            # brace match
            depth = 0
            started = False
            j = i
            while j < len(pat):
                if pat[j] == "{":
                    depth += 1
                    started = True
                elif pat[j] == "}":
                    depth -= 1
                    if started and depth == 0:
                        j += 1
                        break
                j += 1
            block_parts.append(pat[i:j])
            print("got gearBaseBoosts", j - i)
            continue
    if m:
        block_parts.append(m.group(0))
        print("got", name, "via regex")

# Fix gearBoostSummary / withGearStats / rarityIndex if missing from parts
if not any("gearBoostSummary" in p for p in block_parts):
    m = re.search(r"export function gearBoostSummary\([^)]*\)\{[^}]+\}", pat)
    if m:
        block_parts.append(m.group(0))
if not any("withGearStats" in p for p in block_parts):
    m = re.search(r"function withGearStats\([^)]*\)\{[^}]+\}", pat)
    if m:
        block_parts.append(m.group(0))
if not any("rarityIndex" in p for p in block_parts):
    m = re.search(r"function rarityIndex\([^)]*\)\{[^}]+\}", pat)
    if m:
        block_parts.insert(3, m.group(0))

clean = "\n".join(block_parts) + "\n\n"
# Remove existing partial gear symbols then inject clean once before catalog
for sym in ["const GEAR_BOOSTS", "const GEAR_KEYWORDS", "const BOOST_EFFECT_WEIGHTS", "export function gearBaseBoosts", "function gearBaseBoosts", "export function gearBoostSummary", "function withGearStats", "function rarityIndex"]:
    # careful with rarityIndex - may exist originally for other purposes
    pass

# If gearBaseBoosts still in eng from partial, remove from GEAR_KEYWORDS or GEAR_BOOSTS through withGearStats
if "gearBaseBoosts" in eng:
    eng = re.sub(
        r"(?:const GEAR_BOOSTS=\{[\s\S]*?\};\s*)?(?:const GEAR_KEYWORDS=\{[\s\S]*?\};\s*)?(?:const BOOST_EFFECT_WEIGHTS=\{[\s\S]*?\};\s*)?(?:function rarityIndex\([^)]*\)\{[^}]+\}\s*)?(?:export )?function gearBaseBoosts[\s\S]*?function withGearStats\([^)]*\)\{[^}]+\}\s*",
        "",
        eng,
        count=1,
    )
    print("removed old gear inject")

# Don't duplicate rarityIndex if already exists in original engine for other use
if "function rarityIndex" in eng:
    clean = re.sub(r"function rarityIndex\([^)]*\)\{[^}]+\}\s*", "", clean)
    print("omitted rarityIndex from clean (already present)")

if "export function catalog" in eng:
    eng = eng.replace("export function catalog", clean + "export function catalog", 1)
    print("injected clean gear")
else:
    print("NO catalog")

# Wire catalog to use withGearStats on items/relics
# Read catalog body
i = eng.find("export function catalog")
chunk = eng[i : i + 2000]
print("catalog chunk has withGearStats", "withGearStats" in chunk)
# Patch catalog from patch file approach
pat_cat = pat[pat.find("export function catalog") : pat.find("export function catalog") + 2000]
(V44 / "data/REPORTS_V44/_pat_catalog.js").write_text(pat_cat, encoding="utf-8")
(V44 / "data/REPORTS_V44/_cur_catalog2.js").write_text(chunk, encoding="utf-8")

eng_p.write_text(eng, encoding="utf-8")
r = subprocess.run(["node", "--check", str(eng_p)], capture_output=True, text=True)
print("syntax", r.returncode, (r.stderr or "OK")[:500])
print("OP_INFO", eng.count("const OP_INFO"), "gearBase", "gearBaseBoosts" in eng)
