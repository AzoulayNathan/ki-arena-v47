# -*- coding: utf-8 -*-
from pathlib import Path
import re

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
OUT.mkdir(parents=True, exist_ok=True)
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
eng = (V44 / "src/v40/engine.js").read_text(encoding="utf-8")
cards = (V44 / "src/v21/cards.js").read_text(encoding="utf-8")

for key in [
    "home-pack", "function packs", "function worlds", "function modes",
    "if(hidden)", "v22-special-mark", "SP +10", "amount:.35", "amount:.25",
    "event-scene", "damage-float", "paintBattle", "open-packs", "pack-reveal",
    "inventory", "inspect-layout", "world-detail", "mode-focus", "scrollIntoView",
]:
    print(key, app.count(key), eng.count(key) if key.startswith("amount") else "")

# dump key sections
for name, start, n in [
    ("home", "function home(", 1600),
    ("packs", "function packs(", 3500),
    ("worlds", "function worlds(", 1800),
    ("modes", "function modes(", 1800),
    ("event", "function event(", 1200),
    ("mystery", "if(hidden)return", 800),
    ("combat_paint", "function paintBattle", 2000),
    ("open_handler", "open-packs", 900),
]:
    i = app.find(start)
    (OUT / f"_r3_{name}.js").write_text(app[i:i+n] if i>=0 else "MISS", encoding="utf-8")
    print(name, i)

# special mark in cards.js
i = cards.find("v22-special-mark")
(OUT / "_r3_special.js").write_text(cards[max(0,i-80):i+200] if i>=0 else "MISS", encoding="utf-8")
print("special", i)

# heal in engine
for m in re.finditer(r"amount:\.\d+", eng):
    print("heal amt", m.group(0), eng[m.start()-40:m.start()+20])

# event assets elsewhere
for p in (V44 / "assets").rglob("*"):
    if p.is_file() and "event" in p.name.lower():
        print("event asset", p.relative_to(V44))

# pack arts check
for w in ["berserk","db","hxh","jojo","naruto","onepiece"]:
    for k in ["pack-closed.webp","pack-open.webp"]:
        fp = V44 / "assets/worlds" / w / k
        print(w, k, fp.exists(), fp.stat().st_size if fp.exists() else 0)

# older mystery from reports / v28
for p in list((V44/"data").rglob("*mystery*"))[:15]:
    print("myst file", p.relative_to(V44))

# CSS blur top
css = (V44/"src/v44/v30-face-bundle.css").read_text(encoding="utf-8") if (V44/"src/v44/v30-face-bundle.css").exists() else ""
css2 = (V44/"src/v44/cards.css").read_text(encoding="utf-8")
for pat in ["blur", "v21-card-top", "backdrop-filter", "foil", "sheen", "gradient.*top"]:
    print("css", pat, css.count(pat)+css2.count(pat))
