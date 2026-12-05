# -*- coding: utf-8 -*-
from pathlib import Path
import re

app = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js").read_text(encoding="utf-8")
m = re.search(r"addEventListener\(['\"]click['\"][\s\S]{0,2500}", app)
print("click listener:\n", (m.group(0) if m else "none")[:2000])
print("====")
m = re.search(r"a==='page'[\s\S]{0,250}", app)
print("page handler:\n", m.group(0) if m else "missing")
m = re.search(r"function navigate\([\s\S]{0,600}", app)
print("navigate:\n", m.group(0) if m else "missing")
# lock/reveal guards around actions
for pat in ["if(lock", "if(reveal", "openingPacks", "pointerdown"]:
    print(pat, app.count(pat))
