# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib, re, subprocess

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
eng = (V44 / "src/v40/engine.js").read_text(encoding="utf-8")
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
cards = (V44 / "src/v21/cards.js").read_text(encoding="utf-8")
face = (V44 / "src/v44/v30-face-bundle.css").read_text(encoding="utf-8")
css = (V44 / "src/v44/cards.css").read_text(encoding="utf-8")

checks = {
    "heal25": eng.count("amount:.25") >= 1 and "amount:.35" not in eng[eng.find("if(kind==='relic')") : eng.find("if(kind==='relic')") + 300],
    "SP_gone": "SP +10" not in cards,
    "blur_gone": "backdrop-filter:blur" not in face or "backdrop-filter:none" in face + css,
    "mystery_v14": "v14-mystery" in app and "UN DESTIN INCONNU" in app,
    "pack_auto": "schedulePackAutoReveal" in app and "packAutoReveal" in app,
    "pack_flash": "pack-flash" in app or "pack-flash" in css,
    "combat_heavy": "impact-ring" in app and "screen-shake" in css,
    "event_art": "function eventArt" in app and "event-shrine" in app,
    "world_scroll": "scrollIntoView" in app and "world-detail" in app,
    "inv_card": "inventoryMarkup" in app and "compact:true" in app,
    "home_shiny": "home-pack-shiny" in app,
}
for k, v in checks.items():
    print(("OK" if v else "MISS"), k)

# pack uniqueness closed vs open
for w in ["db", "hxh", "naruto", "onepiece", "jojo", "berserk"]:
    a = V44 / f"assets/worlds/{w}/pack-closed.webp"
    b = V44 / f"assets/worlds/{w}/pack-open.webp"
    ha = hashlib.md5(a.read_bytes()).hexdigest()[:8]
    hb = hashlib.md5(b.read_bytes()).hexdigest()[:8]
    print(w, "same" if ha == hb else "diff", a.stat().st_size, b.stat().st_size, ha, hb)

for p in [V44 / "src/v40/app.js", V44 / "src/v40/engine.js", V44 / "src/v21/cards.js"]:
    r = subprocess.run(["node", "--check", str(p)], capture_output=True, text=True)
    print(p.name, r.returncode)
