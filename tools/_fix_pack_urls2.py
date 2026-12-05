# -*- coding: utf-8 -*-
from pathlib import Path
import re

app_path = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js")
app = app_path.read_text(encoding="utf-8")

# Show remaining broken srcs with context
for m in re.finditer(r'src="\\1\?v=p4"', app):
    print("BROKEN @", m.start(), repr(app[m.start() - 60 : m.end() + 40]))

# Fix packs ternary - ensure correct quotes inside template literal
bad_ternary = "assets/worlds/${worldSlug(w)}/${packWorld===w?\\'pack-open\\':\\'pack-closed\\'}.webp?v=p4"
good_ternary = "assets/worlds/${worldSlug(w)}/${packWorld===w?'pack-open':'pack-closed'}.webp?v=p4"
if bad_ternary in app:
    app = app.replace(bad_ternary, good_ternary)
    print("fixed escaped ternary")
else:
    # check what's actually there
    i = app.find("packWorld===w?")
    print("ternary raw", repr(app[i : i + 60]))

# Fix remaining \\1?v=p4 by context
replacements = []
for m in re.finditer(r'src="\\1\?v=p4"', app):
    ctx = app[m.start() - 100 : m.end() + 80]
    if "big-pack" in ctx or "pack-spot" in ctx or "pack47" in ctx or "pack-stage" in ctx:
        replacements.append((m.start(), m.end(), 'src="assets/worlds/${worldSlug(packWorld)}/pack-open.webp?v=p4"'))
    elif "pack-closed" in ctx or "home-pack" in ctx:
        replacements.append((m.start(), m.end(), 'src="assets/worlds/${worldSlug(S.world)}/pack-closed.webp?v=p4"'))
    else:
        replacements.append((m.start(), m.end(), 'src="assets/worlds/${worldSlug(packWorld)}/pack-closed.webp?v=p4"'))
        print("UNKNOWN ctx", repr(ctx))

for start, end, rep in sorted(replacements, reverse=True):
    app = app[:start] + rep + app[end:]
    print("replaced", rep)

# Verify packs() img src raw characters
i = app.find('data-action="pack-world"')
chunk = app[i : i + 220]
print("PACKS CHUNK", chunk)
assert "\\1" not in app or app.count('src="\\1') == 0
assert "packWorld===w?'pack-open':'pack-closed'" in app

app_path.write_text(app, encoding="utf-8")
print("OK remaining broken", len(re.findall(r'src="\\1\?v=p4"', app)))
