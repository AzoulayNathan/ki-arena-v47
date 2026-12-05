# -*- coding: utf-8 -*-
from pathlib import Path

game = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
p47 = game / "_patch_v47_sur_v45"
royal = game / "_patch_v47_royal"

for label, root in [("CUR", game), ("V47", p47), ("ROYAL", royal)]:
    eng_p = root / "src/v40/engine.js"
    app_p = root / "src/v40/app.js"
    eng = eng_p.read_text(encoding="utf-8", errors="ignore") if eng_p.exists() else ""
    app = app_p.read_text(encoding="utf-8", errors="ignore") if app_p.exists() else ""
    print("====", label)
    print(" draft band", "percentile>=.12&&h.percentile<=.34" in eng)
    print(" heal.25", "amount:.25" in eng)
    print(" gearBaseBoosts", "gearBaseBoosts" in eng)
    print(" N:heroes", "N:heroes.length" in eng)
    print(" v47/cards", "v47/cards" in app)
    print(" experience", "experience" in app)
    print(" v48/map", "v48/map" in app or "from '../v48/" in app)
    print(" royal.css refs", "royal" in app.lower())
    print(" imports:")
    for ln in app.splitlines():
        if ln.startswith("import"):
            print("  ", ln[:160])
    # card function snippet
    i = app.find("function card(")
    print(" card fn:", app[i : i + 350].replace("\n", " | ") if i >= 0 else "NONE")
    print()
