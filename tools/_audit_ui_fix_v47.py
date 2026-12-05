# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib, re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
app = (G / "src/v40/app.js").read_text(encoding="utf-8")
css40 = (G / "src/v40/game.css").read_text(encoding="utf-8")
css47 = (G / "src/v47/game.css").read_text(encoding="utf-8")
cards = (G / "src/v44/cards.css").read_text(encoding="utf-8")

print("=== modes CTA snippet ===")
i = app.find("function modes(")
print(app[i : i + 1200])
print("\n=== modeTile ===")
i = app.find("function modeTile")
print(app[i : i + 500] if i >= 0 else "NONE")
print("\n=== fightUnit ===")
i = app.find("function fightUnit")
print(app[i : i + 500])
print("\n=== combat tick KO/cue ===")
for pat in ["cue(", "fallen", "animate47", "type==='ko'", "family==='ko'", ".fallen"]:
    print(pat, app.count(pat))

print("\n=== CSS hits dual-cta/play-xl/mode-focus/fallen ===")
for name, t in [("game40", css40), ("game47", css47), ("cards", cards)]:
    for k in ["dual-cta", "play-xl", "mode-focus", "mode-cta", "fallen", "ko-stamp", "fighter.fallen", "pack-choice", "pack-grid", "big-pack"]:
        print(name, k, t.count(k))

print("\n=== pack md5 ===")
for p in sorted((G / "assets/worlds").rglob("pack-*.webp")):
    h = hashlib.md5(p.read_bytes()).hexdigest()[:10]
    print(p.relative_to(G), p.stat().st_size, h)

print("\n=== cue mapping ===")
i = app.find("function cue(")
print(app[i : i + 1100])
