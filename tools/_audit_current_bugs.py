# -*- coding: utf-8 -*-
from pathlib import Path
import re, json

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
out = V44 / "data/REPORTS_V44"
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
eng = (V44 / "src/v40/engine.js").read_text(encoding="utf-8")

snippets = {}
for label, start, n in [
    ("home", "function home(", 1800),
    ("setup", "function setup(", 2200),
    ("worlds", "function worlds(", 1600),
    ("packs", "function packs(", 2500),
    ("new-run", "a==='new-run'", 500),
    ("start-mode", "a==='start-mode'", 500),
    ("reward", "function reward", 2000),
    ("chooseReward", "chooseReward", 800),
    ("mystery", "v28-mystery", 400),
    ("showReveal", "function showReveal", 900),
]:
    i = app.find(start)
    snippets[label] = app[i : i + n] if i >= 0 else f"MISSING {start}"

(out / "_bug_snips.json").write_text(json.dumps({k: v[:1500] for k, v in snippets.items()}, ensure_ascii=False, indent=2), encoding="utf-8")

# engine reward offers
for pat in ["heal", "relic", "gold", "coins", "chooseReward", "rewardOffers", "boon"]:
    print(pat, len(re.findall(pat, eng, re.I)), "eng;", len(re.findall(pat, app, re.I)), "app")

# pack assets diversity
packs = list((V44 / "assets").rglob("pack*.webp")) + list((V44 / "assets").rglob("*crate*"))
print("pack files", len(packs))
for p in packs[:20]:
    print(" ", p.relative_to(V44))

# sfx
sfx = list((V44 / "assets").rglob("*.wav")) + list((V44 / "assets").rglob("*.mp3")) + list((V44 / "assets").rglob("*.ogg"))
print("sfx", len(sfx))
print("cue(", app.count("cue("), "tone", "tone" in app, "Audio" in app)

# difficulty still in setup?
print("difficulty select", 'id="difficulty"' in app)
print("force end toast", "aventure est déjà en cours" in app)
