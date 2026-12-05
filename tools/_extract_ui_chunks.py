# -*- coding: utf-8 -*-
from pathlib import Path
import re

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
out = V44 / "data/REPORTS_V44"
out.mkdir(parents=True, exist_ok=True)

for name in ["home", "worlds", "setup", "draft", "details", "inspect", "collection", "team-power", "Puissance", "Vital", "palier", "Illustration originale", "artCaption", "artStatus", "mystery"]:
    pass

chunks = {}
for fn in ["home", "worlds", "setup", "draft", "details", "inspect", "collection", "map", "battle"]:
    i = app.find(f"function {fn}(")
    if i < 0:
        chunks[fn] = "NOT FOUND"
        continue
    j = app.find("\nfunction ", i + 1)
    chunks[fn] = app[i : j if j > 0 else i + 3000]

(out / "_ui_home.js").write_text(chunks.get("home", ""), encoding="utf-8")
(out / "_ui_worlds.js").write_text(chunks.get("worlds", ""), encoding="utf-8")
(out / "_ui_setup.js").write_text(chunks.get("setup", ""), encoding="utf-8")
(out / "_ui_draft.js").write_text(chunks.get("draft", ""), encoding="utf-8")
(out / "_ui_details.js").write_text(chunks.get("details", ""), encoding="utf-8")
(out / "_ui_inspect.js").write_text(chunks.get("inspect", ""), encoding="utf-8")

# Grep key strings
keys = [
    "Choisir un monde",
    "Mode réel",
    "10 étapes",
    "reliques actives",
    "+25 %",
    "Puissance",
    "Vital",
    "palier",
    "Illustration originale",
    "non canon",
    "team-power",
    "mystery",
    "artCaption",
    "artStatus",
    "difficulty",
]
hits = {}
for k in keys:
    hits[k] = [m.start() for m in re.finditer(re.escape(k), app)]
(out / "_ui_hits.json").write_text(__import__("json").dumps({k: len(v) for k, v in hits.items()}, indent=2), encoding="utf-8")
print("wrote chunks", {k: len(v) for k, v in chunks.items() if isinstance(v, str)})
print("hits", {k: len(v) for k, v in hits.items()})

# V28 location
dl = Path(r"C:\Users\User\Downloads")
for p in sorted(dl.glob("KI_ARENA_V28*")):
    print("V28", p)
