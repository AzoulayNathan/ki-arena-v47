# -*- coding: utf-8 -*-
from pathlib import Path
V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
i = app.find("function rewards")
j = app.find("function shop")
(V44 / "data/REPORTS_V44/_rewards_full.js").write_text(app[i:j], encoding="utf-8")
print("len", j-i)
# also check node parse more carefully - find unbalanced
chunk = app[i:j]
# count backticks
print("backticks", chunk.count("`"))
# find problematic sequences
import re
for m in re.finditer(r"\$\{[^}]{0,80}", chunk):
    s = m.group(0)
    if s.count("`"):
        print("nested in ${", s[:80])
