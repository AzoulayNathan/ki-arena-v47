# -*- coding: utf-8 -*-
from pathlib import Path

V = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
P = V / "_patch_v45_extract"
pat = (P / "src/v40/app.js").read_text(encoding="utf-8")
cur = (V / "src/v40/app.js").read_text(encoding="utf-8")
for label, t in [("PAT", pat), ("CUR", cur)]:
    i = t.find("function card(")
    print(label, "at", i)
    print(t[i : i + 1200])
    print("====")
# hydrate
for label, t in [("PAT", pat), ("CUR", cur)]:
    for s in ["hydrateCards", "hydrateCinema", "renderCinema", "cardMarkup21"]:
        print(label, s, t.count(s))

# object art sample
oa = (V / "src/v43/object-art.js").read_text(encoding="utf-8")[:800]
print("OA head", oa)
# sample paths from dump
import json

rows = json.loads((V / "reports/object_art_paths_v45.json").read_text(encoding="utf-8"))
from collections import Counter

print(Counter(r["category"] for r in rows))
print("sample paths", rows[:3], rows[100:102])
# how many equipment files exist
eq = list((V / "assets/equipment").rglob("*.webp")) if (V / "assets/equipment").exists() else []
print("equipment webp files", len(eq))
print("original assets", len(list((V / "assets/v44/original").glob("*"))) if (V / "assets/v44/original").exists() else 0)
