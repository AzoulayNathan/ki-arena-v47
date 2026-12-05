# -*- coding: utf-8 -*-
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
app = (G / "src/v40/app.js").read_text(encoding="utf-8")
out = []

# imports
out.append("=== imports ===")
out.append(app[:2500])

# sound47 usage
out.append("\n=== sound47 / animate47 / attackProfile refs ===")
for m in re.finditer(r".{0,60}(sound47|animate47|attackProfile|playSfx|new Audio|assets/sfx).{0,120}", app):
    out.append(m.group().replace("\n", " ")[:220])

# combat event handling
out.append("\n=== combat schedule / tick ===")
for key in ["function scheduleBattle", "function playCombat", "function tickBattle", "function combatStep", "battleLog", "e.type", "cue('hit", "cue(\"hit", "cue('ko", "profile.family"]:
    i = app.find(key)
    out.append(f"-- {key} @ {i}")
    if i >= 0:
        out.append(app[i : i + 1200])

# gallery / experience page
out.append("\n=== gallery / experience pages ===")
for key in ["function gallery", "function experience", "page==='gallery'", "fx-gallery", "effects-gallery", "Galerie", "function atelier", "OBJECT", "gearArt", "itemFace", "recovered"]:
    i = app.find(key)
    out.append(f"{key}: {i}")

# experience import
for p in [G / "src/v47/cards.js", G / "src/v47/recovered-art.js"]:
    t = p.read_text(encoding="utf-8")
    out.append(f"\n=== {p.name} head ===\n" + t[:2000])

# old KO stamp CSS + JS
old = (G / "src/v193/game.css").read_text(encoding="utf-8")
i = old.find("v193-ko-stamp")
out.append("\n=== v193 ko stamp css ===\n" + old[max(0, i - 200) : i + 500])

# search ko stamp in old app
for root in [G, Path(r"C:\Users\User\Downloads\KI_ARENA_V40_EXTRACT\KI_ARENA_V40")]:
    for js in root.rglob("app.js"):
        t = js.read_text(encoding="utf-8", errors="ignore")
        if "ko-stamp" in t or "v193-ko" in t:
            for m in re.finditer(r".{0,40}(ko-stamp|v193-ko).{0,200}", t):
                out.append(f"\nKOJS {js}: {m.group()[:240]}")

# sfx listing + sizes
out.append("\n=== sfx ===")
for p in sorted((G / "assets/sfx").glob("*")):
    out.append(f"{p.name} {p.stat().st_size}")

# find older richer sfx dirs
out.append("\n=== other sfx dirs ===")
for root in Path(r"C:\Users\User\Downloads").glob("KI_ARENA*"):
    sfx = root / "assets" / "sfx"
    if not sfx.exists():
        # nested
        for cand in root.rglob("assets/sfx"):
            files = list(cand.glob("*"))
            if files:
                out.append(f"{cand}: {len(files)} -> {[f.name for f in files[:20]]}")
    else:
        files = list(sfx.glob("*"))
        out.append(f"{sfx}: {len(files)} -> {[f.name for f in files[:20]]}")

# modes / experience / setup dual-cta markup
out.append("\n=== dual-cta markup sites ===")
for m in re.finditer(r"dual-cta[^`]{0,180}", app):
    out.append(m.group()[:200])

# home hero actions CSS
g40 = (G / "src/v40/game.css").read_text(encoding="utf-8")
for key in [".home-hero", ".hero-copy", ".actions.center", ".center"]:
    i = g40.find(key)
    if i >= 0:
        out.append(f"\n## g40 {key}\n" + g40[i : i + 350])

(G / "reports/wiring.txt").write_text("\n".join(out), encoding="utf-8")
print("ok", len(out))
