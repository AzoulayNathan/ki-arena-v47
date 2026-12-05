# -*- coding: utf-8 -*-
from pathlib import Path
app = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js").read_text(encoding="utf-8")
i = app.find("function packs(")
print(app[i : i + 1600])
print("---")
i = app.find("home-pack")
print(app[i - 80 : i + 200])
# look for broken cue near pack
for needle in ["pack-open.webp?v=p4`;cue", "pack-closed.webp?v=p4", "packWorld===w"]:
    print(needle, app.find(needle))
