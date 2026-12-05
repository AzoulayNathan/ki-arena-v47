# -*- coding: utf-8 -*-
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
P = Path(r"C:\Users\User\Downloads\KI_ARENA_V50_PATCH_COMBAT_AUDIO_EXTRACT")
app_path = G / "src/v40/app.js"
app = app_path.read_text(encoding="utf-8")
pat = (P / "src/v40/app.js").read_text(encoding="utf-8")
report = []

# ---- 1) Fix accidental atelier preview wiring ----
# Broken pattern introduced earlier
bad = (
    "const speed=S.settings.speed||1,motion=!!S.settings.motion;"
    "if(S.settings.sound){sfx50(profile.family,{speed,seed:profile.seed});"
    "if(profile.weapon&&profile.family!=='weapon')sfx50('weapon',{speed,seed:profile.seed})}"
    "if(motion){animate50(e,actor,target,profile,{speed,motion,extraTargets});"
    "fxDelay50=delay50(profile,speed);}else {animate47(e,actor,target,profile);}"
)
# Restore atelier-style: original used animate47 directly after attackProfile
# Find surrounding preview-fx / atelier block
if bad in app:
    # In atelier gallery the vars e,actor,target,extraTargets may not exist — restore simple animate47(profile) style
    # Look at patch atelier if any; otherwise use animate47(null,null,null,profile) or original
    # Extract original from patch for preview-fx
    m_pat = re.search(r"a==='preview-fx'[\s\S]{0,900}", pat)
    m_cur = re.search(r"a==='preview-fx'[\s\S]{0,900}", app)
    print("PAT preview:\n", (m_pat.group(0) if m_pat else "none")[:700])
    print("CUR preview:\n", (m_cur.group(0) if m_cur else "none")[:700])

# Show tickBattle from both
for label, src in [("PAT", pat), ("CUR", app)]:
    m = re.search(r"function tickBattle\(\)\{[\s\S]{0,2200}", src)
    print(f"\n==== {label} tickBattle ====")
    print((m.group(0) if m else "missing")[:2000])
