# -*- coding: utf-8 -*-
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
app = (G / "src/v40/app.js").read_text(encoding="utf-8")
out = []

# Pack opening flow
for key in ["openingPacks", "open-packs", "pack47", "function runPack", "pack-spot", "big-pack", "reveal"]:
    idxs = [m.start() for m in re.finditer(re.escape(key), app)]
    out.append(f"{key}: {idxs[:8]}")

i = app.find("a==='open-packs'")
if i < 0:
    i = app.find("open-packs")
out.append("\n=== open-packs handler ===\n" + app[i : i + 2500])

i = app.find("pack47")
out.append("\n=== pack47 ===\n" + app[max(0, i - 200) : i + 2000])

# mystery in card()
i = app.find("v14-mystery")
out.append("\n=== v14-mystery uses ===")
for m in re.finditer(r".{0,80}v14-mystery.{0,120}", app):
    out.append(m.group().replace("\n", " "))

i = app.find("hidden=false")
# card function mystery
i = app.find("if(hidden)")
out.append("\n=== card hidden ===\n" + app[i : i + 900])

# draft mystery
for key in ["draft-choose", "mystery", "hidden:true", "hidden:!0", "a-mystery"]:
    out.append(f"draft key {key}: {app.count(key)}")

i = app.find("function draft")
if i < 0:
    i = app.find("phase==='draft'")
out.append("\n=== draft area ===\n" + app[i : i + 1500] if i >= 0 else "no draft fn")

# art / portrait
i = app.find("function art(")
out.append("\n=== art ===\n" + app[i : i + 400])
i = app.find(".portrait")
out.append(f"portrait refs: {app.count('portrait')}")

# cinemaCard art param
cards = (G / "src/v47/cards.js").read_text(encoding="utf-8")
out.append("\n=== cinemaCard art ===\n" + cards[cards.find("export function cinemaCard") : cards.find("export function cinemaCard") + 800])

# old mystery CSS from v19/v22
for rel in ["src/v19/polish.css", "src/v22/refonte.css", "src/v16/ui.css", "src/v44/cards.css"]:
    t = (G / rel).read_text(encoding="utf-8")
    for pat in ["mystery", "blur", "v14-mystery", "v28-mystery", "berrouill", "inconnu"]:
        if pat in t.lower() or pat in t:
            pass
    # extract mystery blocks
    for m in re.finditer(r"[^\n]{0,40}mystery[^\n]{0,200}", t, re.I):
        if "blur" in m.group().lower() or "filter" in m.group().lower() or "v14" in m.group() or "v28" in m.group() or "a-mystery" in m.group():
            out.append(f"\n{rel}: {m.group()[:220]}")

(G / "reports/pack_mystery_art.txt").write_text("\n".join(out), encoding="utf-8")
print("wrote", len(out), "parts")
