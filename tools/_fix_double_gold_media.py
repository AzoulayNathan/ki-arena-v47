# -*- coding: utf-8 -*-
from pathlib import Path
import re, subprocess, json

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
eng_p = V44 / "src/v40/engine.js"
media_p = V44 / "src/v19/media.js"
eng = eng_p.read_text(encoding="utf-8")
media = media_p.read_text(encoding="utf-8")

# Remove double gold: keep grant only in chooseReward stage2 / treasure path, not inside rewardOffers
# Current: if(kind==='relic'){...;r.coins+=45;return relic?...}
eng2 = eng.replace(
    "r.coins+=45;return relic?[{type:'heal',amount:.35,token:uid()},{type:'relic',id:relic.id,token:uid()}]:[{type:'heal',amount:.45,token:uid()}]}",
    "return relic?[{type:'heal',amount:.35,token:uid()},{type:'relic',id:relic.id,token:uid()}]:[{type:'heal',amount:.45,token:uid()}]}",
    1,
)
if eng2 != eng:
    print("removed coins from rewardOffers")
    eng = eng2
else:
    print("no coins+=45 inside relic offers?")

# Ensure stage2 grants once
if "else if(r.rewardStage===2){r.coins+=45+10*r.act;r.rewards=rewardOffers(r,'relic');}" not in eng:
    if "else if(r.rewardStage===2)r.rewards=rewardOffers(r,'relic');" in eng:
        eng = eng.replace(
            "else if(r.rewardStage===2)r.rewards=rewardOffers(r,'relic');",
            "else if(r.rewardStage===2){r.coins+=45+10*r.act;r.rewards=rewardOffers(r,'relic');}",
            1,
        )
        print("stage2 gold added")
    else:
        print("stage2 already?", "rewardStage===2" in eng)

# Treasure already: r.coins+=35+10*r.act before relic offers - good, don't double via rewardOffers

eng_p.write_text(eng, encoding="utf-8")

# Verify media equipmentArtUrl
i = media.find("function equipmentArtUrl")
(OUT / "_equip_url_now.js").write_text(media[max(0, i - 80) : i + 500], encoding="utf-8")
print(media[max(0, i - 100) : i + 350])

# Fix media if broken (optional chaining on OBJECT_ART import)
# Check syntax
r = subprocess.run(["node", "--check", str(media_p)], capture_output=True, text=True)
print("media", r.returncode, (r.stderr or "OK")[:400])
r = subprocess.run(["node", "--check", str(eng_p)], capture_output=True, text=True)
print("eng", r.returncode, (r.stderr or "OK")[:200])

# If media import uses require nonsense, clean it
if "require?null" in media or "const _oa=OBJECT_ART" in media:
    print("media has inject")
# Read head
print("media head", media[:250])
