# -*- coding: utf-8 -*-
from pathlib import Path
import re, subprocess, json

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
eng_p = V44 / "src/v40/engine.js"
app_p = V44 / "src/v40/app.js"
media_p = V44 / "src/v19/media.js"
eng = eng_p.read_text(encoding="utf-8")
app = app_p.read_text(encoding="utf-8")

# 1) Fix relic offers: heal + relic only; gold granted when entering stage 2
old = "if(kind==='relic'){const relic=take(r,c.relics.filter(x=>!r.relics.includes(x.id)&&x.tier<=Math.min(4,1+r.act+(r.node?.kind==='boss'?1:0))));return [{type:'heal',amount:.35,token:uid()},...(relic?[{type:'relic',id:relic.id,token:uid()}]:[]),{type:'coins',amount:45,token:uid()}]}"
new = (
    "if(kind==='relic'){const relic=take(r,c.relics.filter(x=>!r.relics.includes(x.id)&&x.tier<=Math.min(4,1+r.act+(r.node?.kind==='boss'?1:0))));"
    "return relic?[{type:'heal',amount:.35,token:uid()},{type:'relic',id:relic.id,token:uid()}]"
    ":[{type:'heal',amount:.45,token:uid()}]}"
)
if old in eng:
    eng = eng.replace(old, new, 1)
    print("relic offers fixed")
else:
    # flexible
    m = re.search(r"if\(kind==='relic'\)\{.*?\n", eng)
    print("current relic line:", eng[eng.find("if(kind==='relic')") : eng.find("if(kind==='relic')") + 350])
    m = re.search(
        r"if\(kind==='relic'\)\{const relic=take\([^;]+;return \[.*?\]\}",
        eng,
    )
    if m:
        eng = eng[: m.start()] + new + eng[m.end() :]
        print("relic offers fixed flex")
    else:
        print("RELIC FIX FAILED")

# 2) Auto gold when entering relic stage via chooseReward
old_cr = "else if(r.rewardStage===2)r.rewards=rewardOffers(r,'relic');"
new_cr = "else if(r.rewardStage===2){r.coins+=45+10*r.act;r.rewards=rewardOffers(r,'relic');}"
if old_cr in eng:
    eng = eng.replace(old_cr, new_cr, 1)
    print("auto gold on stage2")
else:
    print("stage2 pattern miss", "rewardStage===2" in eng)

# 3) Combat win already grants coins? find line
m = re.search(r"r\.coins\+=\d+[^;]*;r\.rewardStage=0", eng)
print("combat gold", m.group(0) if m else "check")
for m in re.finditer(r".{0,40}rewardStage=0.{0,80}", eng):
    print(" ", m.group(0))

# Ensure combat victory grants gold
if "r.rewardStage=0;r.rewards=rewardOffers(r,'hero')" in eng:
    if "r.coins+=" not in eng[eng.find("r.rewardStage=0;r.rewards=rewardOffers(r,'hero')") - 80 : eng.find("r.rewardStage=0;r.rewards=rewardOffers(r,'hero')")]:
        eng = eng.replace(
            "r.rewardStage=0;r.rewards=rewardOffers(r,'hero')",
            "r.coins+=35+(r.node?.kind==='boss'?50:15);r.rewardStage=0;r.rewards=rewardOffers(r,'hero')",
            1,
        )
        print("combat gold injected")
    else:
        print("combat gold already near")

eng_p.write_text(eng, encoding="utf-8")

# 4) Wire equipmentArtUrl to prefer v43 object-art scraped paths
media = media_p.read_text(encoding="utf-8") if media_p.exists() else ""
(OUT / "_media_equip.txt").write_text(
    "\n".join(
        media[m.start() : m.start() + 400]
        for m in re.finditer(r"function equipmentArtUrl|export function equipmentArtUrl|equipmentArtUrl\s*=", media)
    )
    or "MISS",
    encoding="utf-8",
)
print("equipmentArtUrl present", "equipmentArtUrl" in media)

# Patch media.js to consult OBJECT_ART / gearArt40 if not already
if "gearArt40" not in media and "object-art" not in media and "equipmentArtUrl" in media:
    # prepend import and wrap
    if not media.startswith("import"):
        pass
    # Find function body
    m = re.search(r"(export )?function equipmentArtUrl\(([^)]*)\)\{", media)
    if m:
        # inject at start of function: try v43 path
        insert = (
            m.group(0)
            + "try{const {gearArt40}=require?null:null}catch(e){}"
        )
        # Better: add ES import at top
    # Add import
    if "from '../v40/art.js'" not in media and "from '../v43/object-art.js'" not in media:
        media = "import {OBJECT_ART} from '../v43/object-art.js';\n" + media
        m = re.search(r"function equipmentArtUrl\(([^)]*)\)\{", media)
        if m:
            arg = m.group(1).split(",")[0].strip() or "h"
            inject = (
                f"function equipmentArtUrl({m.group(1)}){{"
                f"const _oa=OBJECT_ART?.[{arg}?.id]||OBJECT_ART?.[{arg}?.asset];"
                f"if(_oa?.path)return _oa.path;"
            )
            media = media[: m.start()] + inject + media[m.end() :]
            media_p.write_text(media, encoding="utf-8")
            print("media wired to OBJECT_ART")
        else:
            print("equip fn miss after import")
    else:
        print("media already has object-art import")
else:
    print("skip media wire", "gearArt40" in media, "object-art" in media)

# 5) modes dual-cta verify + home play-alt color already in css
# Ensure modes has dual-cta
if 'mode-focus' in app and 'dual-cta' not in app[app.find("function modes") : app.find("function modes") + 1200]:
    print("modes dual-cta missing - check")
else:
    print("modes dual ok-ish")

# 6) reward UI track already "Soin ou relique"
print("reward track", "Soin ou relique" in app)

r = subprocess.run(["node", "--check", str(eng_p)], capture_output=True, text=True)
print("eng syntax", r.returncode, (r.stderr or "OK")[:200])
r = subprocess.run(["node", "--check", str(app_p)], capture_output=True, text=True)
print("app syntax", r.returncode, (r.stderr or "OK")[:200])
if media_p.exists():
    r = subprocess.run(["node", "--check", str(media_p)], capture_output=True, text=True)
    print("media syntax", r.returncode, (r.stderr or "OK")[:300])

# verify relic offers now
eng = eng_p.read_text(encoding="utf-8")
i = eng.find("if(kind==='relic')")
(OUT / "_rewardOffers.js").write_text(eng[i : i + 450], encoding="utf-8")
print("verify", eng[i : i + 280])
