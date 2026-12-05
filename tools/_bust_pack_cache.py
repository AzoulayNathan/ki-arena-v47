# -*- coding: utf-8 -*-
from pathlib import Path
import re

app_path = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js")
app = app_path.read_text(encoding="utf-8")

# Find pack image URLs
for m in re.finditer(r"assets/worlds/\$\{[^}]+\}/pack-[a-z]+\.webp[^\"']*", app):
    print("FOUND", m.group())

app2 = re.sub(
    r"(assets/worlds/\$\{[^}]+\}/pack-(?:open|closed)\.webp)(?:\?v=p4)?",
    r"\1?v=p4",
    app,
)
# home pack shiny button
app2 = re.sub(
    r"(assets/worlds/\$\{worldSlug\(S\.world\)\}/pack-closed\.webp)(?:\?v=p4)?",
    r"\1?v=p4",
    app2,
)
# any remaining literal
app2 = app2.replace("pack-closed.webp\"", "pack-closed.webp?v=p4\"")
app2 = app2.replace("pack-open.webp\"", "pack-open.webp?v=p4\"")
# undo double
app2 = app2.replace("webp?v=p4?v=p4", "webp?v=p4")

app_path.write_text(app2, encoding="utf-8")
print("count", app2.count("webp?v=p4"))
for m in re.finditer(r"assets/worlds/[^\"']+pack-[a-z]+\.webp[^\"']*", app2):
    print("NOW", m.group()[:120])
