# -*- coding: utf-8 -*-
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
out = G / "reports" / "fix_targets.txt"

def snip(label, text, patterns, win=400):
    lines = [f"\n==== {label} ===="]
    for pat in patterns:
        for m in re.finditer(pat, text, re.I):
            a = max(0, m.start() - 80)
            b = min(len(text), m.end() + win)
            lines.append(f"--- {pat} @ {m.start()}")
            lines.append(text[a:b].replace("\n", "\\n")[:900])
            if len(lines) > 80:
                return "\n".join(lines)
    return "\n".join(lines)

parts = []
cards = (G / "src/v44/cards.css").read_text(encoding="utf-8")
parts.append(snip("cards.css dual/play", cards, [r"dual-cta[^{]*\{[^}]+\}", r"play-xl[^{]*\{[^}]+\}", r"\.actions[^{]*\{[^}]+\}", r"mode-focus[^{]*\{[^}]+\}"]))

# Also grab nearby blocks by index
for key in ["dual-cta", "play-xl", ".actions.center", "mode-focus"]:
    i = cards.find(key)
    if i >= 0:
        parts.append(f"\n## cards near {key}\n" + cards[max(0, i - 100) : i + 500])

g40 = (G / "src/v40/game.css").read_text(encoding="utf-8")
for key in [".fighter.fallen", "fallen", "pack-choice", "mode-focus", "inventory"]:
    i = g40.find(key)
    if i >= 0:
        parts.append(f"\n## game40 near {key}\n" + g40[max(0, i - 80) : i + 600])

g47 = (G / "src/v47/game.css").read_text(encoding="utf-8")
for key in [".fighter.fallen", "fallen", "fx47", "pack-choice"]:
    i = g47.find(key)
    if i >= 0:
        parts.append(f"\n## game47 near {key}\n" + g47[max(0, i - 80) : i + 600])

app = (G / "src/v40/app.js").read_text(encoding="utf-8")
for key in ["function modes(", "function home(", "function experience(", "function sound47", "function cue(", "function fightUnit", "type==='ko'", "OBJECT_ART", "function inventory", "pack-closed", "fxGallery", "function animate47", "impact"]:
    i = app.find(key)
    if i >= 0:
        parts.append(f"\n## app near {key}\n" + app[i : i + 900])

exp = (G / "src/v47/experience.js").read_text(encoding="utf-8")
parts.append("\n## experience.js full\n" + exp)

# list sfx
sfx = list((G / "assets/sfx").glob("*")) if (G / "assets/sfx").exists() else []
parts.append("\n## sfx files\n" + "\n".join(f"{p.name} {p.stat().st_size}" for p in sorted(sfx)))

# list recovered / object art
for sub in ["assets/v47/recovered", "assets/objects", "assets/equipment", "assets/items"]:
    p = G / sub
    if p.exists():
        files = list(p.rglob("*"))[:40]
        parts.append(f"\n## {sub} ({len(list(p.rglob('*')))} files)\n" + "\n".join(str(f.relative_to(G)) for f in files[:30]))

out.write_text("\n".join(parts), encoding="utf-8")
print("wrote", out, "chars", out.stat().st_size)
