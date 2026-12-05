# -*- coding: utf-8 -*-
from pathlib import Path

app = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js").read_text(encoding="utf-8")
i = app.find("function card(")
print(app[i : i + 1800])
print("\n==== ART ====")
print(app[app.find("function art(") : app.find("function art(") + 700])
print("\n==== OPEN PACKS ====")
i = app.find("a==='open-packs'")
print(app[i : i + 1100])
