# -*- coding: utf-8 -*-
from pathlib import Path
import re

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")

for key in [
    "new-run",
    "draft-choose",
    "start-mode",
    "retire",
    "sound",
    "Audio",
    "mystery",
    "atelier",
    "reveal",
    "pack",
]:
    idxs = [m.start() for m in re.finditer(re.escape(key), app)]
    print(key, len(idxs))

# new-run handler
for pat in [
    r"action==='new-run'",
    r'action==="new-run"',
    r"a==='new-run'",
    r"case 'new-run'",
]:
    m = re.search(pat, app)
    if m:
        (OUT / "_newrun_handler.js").write_text(app[m.start() - 100 : m.start() + 700], encoding="utf-8")
        print("newrun", pat, m.start())
        break

m = re.search(r"action==='draft-choose'|a==='draft-choose'", app)
if m:
    (OUT / "_draft_choose.js").write_text(app[m.start() - 100 : m.start() + 900], encoding="utf-8")
    print("draft-choose", m.start())

for fn in ["packs", "atelier", "collection", "modes"]:
    m = re.search(rf"function {fn}\(", app)
    if m:
        (OUT / f"_{fn}.js").write_text(app[m.start() : m.start() + 3500], encoding="utf-8")
        print(fn, "ok")

# card / face / mystery markup
for name in ["card", "face", "details", "hiddenCard", "mysteryArt"]:
    m = re.search(rf"function {name}\(", app)
    print("fn", name, m.start() if m else None)

# find cardMarkup21 import/usage
m = re.search(r".{0,80}cardMarkup21.{0,120}", app)
(OUT / "_card_markup.txt").write_text(m.group(0) if m else "MISS", encoding="utf-8")

# sound hits
hits = []
for m in re.finditer(r".{40}(new Audio|playSound|sound\(|tone\(|AudioContext|oscillator).{60}", app, re.I):
    hits.append(m.group(0).replace("\n", " "))
(OUT / "_sound_hits.txt").write_text("\n".join(hits[:50]), encoding="utf-8")
print("sound", len(hits))

# CSS mystery + draft + dual-cta
css = ""
for p in [
    V44 / "src/v40/game.css",
    V44 / "src/v44/cards.css",
    V44 / "src/v44/v30-face-bundle.css",
]:
    if p.exists():
        css += f"\n/* === {p.name} === */\n" + p.read_text(encoding="utf-8")

for sel in [
    "play-xl",
    "play-alt",
    "dual-cta",
    "sticky-cta",
    "v28-mystery",
    "mystery-emblem",
    "draft-offers",
    "offer",
    "pack-",
    "atelier",
    "gallery",
    "object-fit",
    "v21-art",
    "v21-face",
]:
    print("css", sel, css.count(sel))

# extract mystery CSS block
m = re.search(r"\.v28-mystery[^{]*\{[^}]+\}", css)
(OUT / "_mystery_css.txt").write_text(m.group(0) if m else "MISS mystery css", encoding="utf-8")

m = re.search(r"\.play-xl[^{]*\{[^}]+\}(?:\s*\.play-alt[^{]*\{[^}]+\})?", css)
(OUT / "_play_css.txt").write_text(m.group(0) if m else "MISS play css", encoding="utf-8")

# crate assets
crates = list((V44 / "assets").rglob("*crate*")) + list((V44 / "assets").rglob("*pack*"))
(OUT / "_crate_files.txt").write_text(
    "\n".join(str(p.relative_to(V44)) for p in sorted(set(crates))[:200]),
    encoding="utf-8",
)
print("crate/pack files", len(set(crates)))
