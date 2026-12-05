# -*- coding: utf-8 -*-
from pathlib import Path

app_path = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js")
app = app_path.read_text(encoding="utf-8")

# Fix broken \1?v=p4 placeholders introduced by bad regex
# packs grid image
bad1 = '<img src="\\1?v=p4" alt="Pack ${E.NAMES[w]}">'
good1 = '<img src="assets/worlds/${worldSlug(w)}/${packWorld===w?\'pack-open\':\'pack-closed\'}.webp?v=p4" alt="Pack ${E.NAMES[w]}">'
if bad1 not in app:
    # try raw form as stored
    bad1 = '<img src="\\1?v=p4" alt="Pack ${E.NAMES[w]}">'
# In file the backslash-1 may be stored as \1
idx = app.find('src="\\1?v=p4"')
print("idx backslash1", idx)
idx2 = app.find('src="\1?v=p4"')
print("idx ctrl-A?", idx2)

# Replace all broken src="\1?v=p4"
count = 0
while True:
    i = app.find('src="')
    # search specifically
    break

import re
matches = list(re.finditer(r'src="\\?1\?v=p4"', app))
print("matches", len(matches), [m.group() for m in matches])
# Also literal characters \ and 1
matches2 = list(re.finditer(r'src=".{1,8}\?v=p4"', app))
print("loose", [(m.group(), m.start()) for m in matches2[:10]])

# Fix packs() image specifically via unique context
old_packs_img = None
for cand in [
    '<img src="\\1?v=p4" alt="Pack ${E.NAMES[w]}">',
    '<img src="\1?v=p4" alt="Pack ${E.NAMES[w]}">',
]:
    if cand in app:
        old_packs_img = cand
        print("found packs cand")
        break

# Use unique surrounding context replacement
marker = 'data-action="pack-world" data-world="${w}"><img src="'
i = app.find(marker)
print("pack-world marker", i)
if i >= 0:
    j = app.find('" alt="Pack ${E.NAMES[w]}">', i)
    print("alt end", j, "between", repr(app[i + len(marker) : j]))
    app = app[: i + len(marker)] + "assets/worlds/${worldSlug(w)}/${packWorld===w?'pack-open':'pack-closed'}.webp?v=p4" + app[j:]

marker2 = 'class="home-pack home-pack-shiny"><img src="'
i = app.find(marker2)
print("home marker", i)
if i >= 0:
    j = app.find('" alt="Pack ${E.NAMES[S.world]}">', i)
    print("home between", repr(app[i + len(marker2) : j]))
    app = app[: i + len(marker2)] + "assets/worlds/${worldSlug(S.world)}/pack-closed.webp?v=p4" + app[j:]

# Fix big-pack / opening stage if broken
# search pack-open.webp near cue corruption
k = app.find("pack-open.webp?v=p4`;cue")
print("corrupt cue", k)
if k >= 0:
    print(repr(app[k - 120 : k + 80]))

# Fix any remaining \1?v=p4
app = app.replace('src="\\1?v=p4"', 'src="assets/worlds/db/pack-closed.webp?v=p4"')  # temporary fallback - better find context
# Actually remove leftover control
app = app.replace('src="\x01?v=p4"', 'src="assets/worlds/db/pack-closed.webp?v=p4"')

app_path.write_text(app, encoding="utf-8")

# verify
app = app_path.read_text(encoding="utf-8")
i = app.find("function packs(")
snippet = app[i : i + 700]
print("VERIFY packs snippet img:")
import re
print(re.findall(r'<img src="[^"]+"', snippet))
i = app.find("home-pack home-pack-shiny")
print(re.findall(r'<img src="[^"]+"', app[i : i + 200]))
