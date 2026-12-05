# -*- coding: utf-8 -*-
from pathlib import Path
import re
app = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js").read_text(encoding="utf-8")
out = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\data\REPORTS_V44")

for fn in ["battle", "combat", "fighter", "roster", "unitCard", "battleCard"]:
    i = app.find(f"function {fn}(")
    print(fn, i)

# find data-unit=
i = app.find("data-unit=")
(out/"_battle_unit_markup.js").write_text(app[max(0,i-300):i+500], encoding="utf-8")
print("data-unit contexts", app.count("data-unit="))

# animateBattle full
i = app.find("function animateBattle")
j = app.find("\nfunction ", i+1)
(out/"_animate_battle.js").write_text(app[i:j], encoding="utf-8")

# roster
i = app.find("function roster(")
(out/"_roster.js").write_text(app[i:i+800], encoding="utf-8")

# missing portraits count
from collections import Counter
media = (Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v19\media.js")).read_text(encoding="utf-8")
print("equipmentArtUrl", "function equipmentArtUrl" in media)
