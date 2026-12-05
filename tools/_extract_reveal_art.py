# -*- coding: utf-8 -*-
from pathlib import Path
import re, json

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")

m = re.search(r"function showReveal\(", app)
if m:
    # find end roughly
    (OUT / "_show_reveal.js").write_text(app[m.start() : m.start() + 1200], encoding="utf-8")
    print("showReveal", m.start())
else:
    print("no showReveal")

m = re.search(r"function card\(", app)
(OUT / "_card_fn.js").write_text(app[m.start() : m.start() + 900], encoding="utf-8")
print("card", m.start())

m = re.search(r"function face\(", app)
(OUT / "_face_fn.js").write_text(app[m.start() : m.start() + 600], encoding="utf-8")

# mystery markup in card
m = re.search(r"hidden\s*\?|v28-mystery|mystery", app)
# find where hidden cards rendered
for m in re.finditer(r".{0,60}v28-mystery.{0,200}", app):
    (OUT / "_mystery_markup.txt").write_text(m.group(0), encoding="utf-8")
    print("mystery markup found")
    break

# art.js
art = V44 / "src/v40/art.js"
if art.exists():
    t = art.read_text(encoding="utf-8")
    (OUT / "_art_js_head.js").write_text(t[:2000], encoding="utf-8")
    print("art.js", len(t))

# missing images: scan heroes/items for art paths
# find how art URL built
m = re.search(r"function artUrl|function portrait|artFor|\.art\b|portraitSrc|imgSrc", app)
print("art helpers", [x.group(0) for x in re.finditer(r"function \w*[Aa]rt\w*\(|function portrait\w*\(", app)][:10])

# Check equipment assets
equip_dirs = list((V44 / "assets").rglob("*equip*")) + list((V44 / "assets").rglob("*item*")) + list((V44 / "assets").rglob("*relic*"))
print("equip dirs", len(equip_dirs))
(OUT / "_equip_paths.txt").write_text("\n".join(str(p.relative_to(V44)) for p in sorted(equip_dirs)[:100]), encoding="utf-8")

# Look for previous scrap reports / missing lists
for p in (V44 / "data").rglob("*miss*"):
    print("miss file", p.relative_to(V44))
for p in (V44 / "data").rglob("*crate*"):
    print("crate data", p.relative_to(V44))
for p in (V44 / "data").rglob("*scrap*"):
    print("scrap", p.relative_to(V44))

# CSS for reveal
css = (V44 / "src/v40/game.css").read_text(encoding="utf-8")
m = re.search(r"\.reveal[^{]*\{[^}]+\}", css)
(OUT / "_reveal_css.txt").write_text(
    "\n".join(re.findall(r"[^\n]*reveal[^\n]*\{[^}]+\}", css)[:15]),
    encoding="utf-8",
)
print("reveal css blocks", len(re.findall(r"reveal", css)))

# play-alt color
m = re.search(r"\.play-alt[^{]*\{[^}]+\}", css)
print("play-alt", m.group(0) if m else "MISS")
(OUT / "_play_alt.txt").write_text(m.group(0) if m else "MISS", encoding="utf-8")

# dual-cta
m = re.search(r"\.dual-cta[^{]*\{[^}]+\}", css)
print("dual-cta", m.group(0) if m else "MISS")
