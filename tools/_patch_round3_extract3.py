# -*- coding: utf-8 -*-
from pathlib import Path
import re

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")

for pat in ["a==='world'", "a==='mode-preview'", "a==='page'", "inventoryMarkup", "settings={", "defaultSettings", "packAuto", "autoReveal"]:
    print(pat, app.find(pat))

j = app.find("a==='world'")
(OUT / "_r3_world_h.js").write_text(app[j:j+400], encoding="utf-8")
j = app.find("a==='mode-preview'")
(OUT / "_r3_mode_h.js").write_text(app[j:j+400], encoding="utf-8")
j = app.find("function inventoryMarkup")
(OUT / "_r3_invm.js").write_text(app[j:j+2000] if j>=0 else "MISS", encoding="utf-8")

# find settings init
m = re.search(r"settings\s*:\s*\{[^}]{20,400}\}", app)
if m:
    (OUT / "_r3_settings_obj.js").write_text(m.group(0), encoding="utf-8")
    print("settings obj ok")
else:
    m = re.search(r"S\.settings\s*=\s*\{[^}]+\}", app)
    print("alt", m.group(0)[:200] if m else None)

# worlds/modes layout CSS
css = (V44 / "src/v40/game.css").read_text(encoding="utf-8")
for sel in [".world-layout", ".world-detail", ".mode-focus", ".pack-layout", ".big-pack", ".home-pack", ".inspect-layout", ".inventory-gear"]:
    j = css.find(sel)
    print("css", sel, j)
    if j >= 0:
        (OUT / f"_r3_css_{sel.strip('.')}.txt").write_text(css[j:j+350], encoding="utf-8")

# Compare pack images across versions for wrong arts
import hashlib
for ver in ["V31", "V30", "V28", "V23"]:
    root = Path(rf"C:\Users\User\Downloads\KI_ARENA_{ver}")
    if not root.exists():
        root = Path(rf"C:\Users\User\Downloads\KI_ARENA_{ver}_LOCAL")
    if not root.exists():
        continue
    packs = list(root.rglob("pack-closed.webp"))[:20]
    print(ver, "packs found", len(packs), packs[0] if packs else None)
