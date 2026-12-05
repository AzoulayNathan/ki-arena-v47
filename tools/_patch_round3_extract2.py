# -*- coding: utf-8 -*-
from pathlib import Path
import re

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")

i = app.find("function animateBattle")
(OUT / "_r3_animate.js").write_text(app[i:i+2500], encoding="utf-8")

# open-packs handler
m = re.search(r"a==='open-packs'[^;]{0,20}", app)
if m:
    (OUT / "_r3_open_h.js").write_text(app[m.start()-50:m.start()+1200], encoding="utf-8")

# pack-reveal / reveal-all
for pat in ["a==='pack-reveal'", "a==='reveal-all'", "a==='pack-world'", "a==='world'", "a==='mode-preview'"]:
    j = app.find(pat)
    print(pat, j)
    if j >= 0:
        (OUT / f"_r3_h_{pat.split('=')[-1].strip(chr(39))}.js").write_text(app[j:j+500], encoding="utf-8")

# worldSlug, runScene, bg
for fn in ["worldSlug", "runScene", "function bg", "function face", "function inspect"]:
    j = app.find(fn)
    print(fn, j)
    if j >= 0:
        (OUT / f"_r3_{fn.replace(' ','_')}.js").write_text(app[j:j+600], encoding="utf-8")

# settings defaults
j = app.find("settings:")
if j < 0:
    j = app.find("S.settings")
(OUT / "_r3_settings.js").write_text(app[j:j+800] if j>=0 else "MISS", encoding="utf-8")

# inventory modal markup
j = app.find("type==='inventory'")
(OUT / "_r3_inv.js").write_text(app[j:j+1500] if j>=0 else "MISS", encoding="utf-8")

# inspect modal
j = app.find("type==='inspect'")
(OUT / "_r3_insp.js").write_text(app[j:j+1200] if j>=0 else "MISS", encoding="utf-8")

# CSS blur in face bundle - find v21-card-top
css = (V44 / "src/v44/v30-face-bundle.css").read_text(encoding="utf-8")
for m in re.finditer(r".{0,40}(blur|v21-card-top|backdrop).{0,120}", css):
    pass
blocks = []
for sel in [".v21-card-top", "backdrop-filter", "filter:blur", ".v21-reflection", ".card-foil", "v21-art"]:
    idx = 0
    while True:
        j = css.find(sel, idx)
        if j < 0:
            break
        blocks.append(css[max(0, j-30):j+200])
        idx = j + len(sel)
(OUT / "_r3_blur_css.txt").write_text("\n---\n".join(blocks[:25]), encoding="utf-8")

# event scenes available
scenes = list((V44 / "assets/v24/scenes").glob("*.webp")) if (V44 / "assets/v24/scenes").exists() else []
print("scenes", [p.name for p in scenes])
# also v43 worlds
for p in (V44 / "assets").rglob("*event*"):
    if p.suffix.lower() in {".webp", ".png", ".jpg", ".svg"}:
        print(" ", p.relative_to(V44))

# older mystery from V28 CSS in reports
snip = (OUT / "_v28_mystery_ctx.txt").read_text(encoding="utf-8") if (OUT / "_v28_mystery_ctx.txt").exists() else ""
print("v28 ctx len", len(snip))
(OUT / "_r3_v28_m.txt").write_text(snip[:2000], encoding="utf-8")
