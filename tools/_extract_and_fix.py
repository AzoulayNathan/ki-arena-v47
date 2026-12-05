# -*- coding: utf-8 -*-
from pathlib import Path
import re, hashlib, json

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
OUT.mkdir(parents=True, exist_ok=True)

app_p = V44 / "src/v40/app.js"
eng_p = V44 / "src/v40/engine.js"
css_p = V44 / "src/v44/cards.css"
game_css = V44 / "src/v40/game.css"
app = app_p.read_text(encoding="utf-8")
eng = eng_p.read_text(encoding="utf-8")

# --- reward UI ---
i = app.find("function reward")
(OUT / "_reward_fn.js").write_text(app[i : i + 1800], encoding="utf-8")

# Find boon-art / heal string
for pat in ["boon-art", "Souffle", "Provisions", "reward-options", "type==='heal'"]:
    j = app.find(pat)
    print(pat, j)

# Fix reward UI with flexible match
m = re.search(
    r"icon\(o\.type==='heal'\?'heart':'coin'\).*?</p>",
    app,
)
if m:
    print("found icon heal/coin", m.group(0)[:120])
    new = "icon(o.type==='heal'?'heart':o.type==='relic'?'star':'coin')<h2>${o.type==='heal'?'Souffle partagé':o.type==='relic'?'Relique':'Provisions'}</h2><p>${o.type==='heal'?`Rend ${Math.round((o.amount||.35)*100)} % des PV max aux survivants.`:o.type==='relic'?'Une relique pour la suite.':'Or déjà crédité.'}</p>"
    app = app[: m.start()] + new + app[m.end() :]
    print("reward ui replaced")
else:
    # try alternate
    m2 = re.search(r"o\.type==='heal'\?'heart'", app)
    print("alt", m2.start() if m2 else None)
    if m2:
        (OUT / "_around_heal.txt").write_text(app[m2.start() - 40 : m2.start() + 400], encoding="utf-8")

# draft reveal / mystery
for key in ["mystery", "draft", "reveal", "pack-preview", "crate", "atelier", "play-xl", "play-alt", "new-run", "difficulty"]:
    print(key, app.count(key), eng.count(key) if key in ("difficulty", "heal", "relic", "mystery") else "")

# Engine rewardOffers
i = eng.find("rewardOffers")
if i < 0:
    i = eng.find("kind==='relic'")
(OUT / "_engine_reward.js").write_text(eng[max(0, i - 100) : i + 600], encoding="utf-8")

# Pack diversity
packs = list((V44 / "assets/worlds").rglob("pack-*.webp")) + list((V44 / "assets").rglob("pack-*.webp"))
hashes = {}
for p in packs:
    h = hashlib.md5(p.read_bytes()).hexdigest()[:8]
    hashes.setdefault(h, []).append(str(p.relative_to(V44)))
(OUT / "_pack_hashes.json").write_text(json.dumps({k: v for k, v in hashes.items()}, indent=2), encoding="utf-8")
print("packs", len(packs), "unique", len(hashes))

# Check home/setup CTAs
i = app.find("function home")
(OUT / "_home.js").write_text(app[i : i + 1500] if i >= 0 else "MISS", encoding="utf-8")
i = app.find("function setup")
(OUT / "_setup.js").write_text(app[i : i + 2000] if i >= 0 else "MISS", encoding="utf-8")
i = app.find("function worlds")
(OUT / "_worlds.js").write_text(app[i : i + 2000] if i >= 0 else "MISS", encoding="utf-8")
i = app.find("function modes")
(OUT / "_modes.js").write_text(app[i : i + 1500] if i >= 0 else "MISS", encoding="utf-8")
i = app.find("function draft")
(OUT / "_draft.js").write_text(app[i : i + 2500] if i >= 0 else "MISS", encoding="utf-8")
i = app.find("mystery")
# find mystery markup
m = re.search(r"mystery[^;]{0,200}", app)
print("mystery sample", m.group(0)[:100] if m else None)

app_p.write_text(app, encoding="utf-8")
print("written app")
