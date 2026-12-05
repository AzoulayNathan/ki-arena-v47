# -*- coding: utf-8 -*-
from pathlib import Path
import re
import subprocess

GAME = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
app = (GAME / "src/v40/app.js").read_text(encoding="utf-8")
eng = (GAME / "src/v40/engine.js").read_text(encoding="utf-8")
css47 = (GAME / "src/v47/game.css").read_text(encoding="utf-8")
css48 = (GAME / "src/v48/royal.css").read_text(encoding="utf-8")
cards47 = (GAME / "src/v47/cards.js").read_text(encoding="utf-8")
cinema_old = (GAME / "src/v44/cinema-template.css").read_text(encoding="utf-8")

print("=== RULES ===")
checks = {
    "draft .12-.34": "h.percentile>=.12&&h.percentile<=.34" in eng,
    "heal .25": "amount:.25" in eng,
    "gearBaseBoosts": "export function gearBaseBoosts" in eng,
    "N heroes": "N:heroes.length" in eng,
    "encounter centre": "h.percentile-centre" in eng,
}
for k, v in checks.items():
    print(("OK" if v else "FAIL"), k)

print("\n=== TEMPLATE WIRING ===")
i = app.find("function card(")
snippet = app[i : i + 900]
print("uses cinemaCard", "cinemaCard(" in snippet)
print("uses cardMarkup21 in card()", "cardMarkup21(" in snippet)
print("mystery v14 kept", "v14-mystery" in snippet)
print("mapMarkup48 used", "mapMarkup48(" in app)
print("animate47 used", "animate47(" in app)
print("sound47 used", "sound47(" in app)
print("atmosphere used", "atmosphere(" in app)

print("\n=== CSS SCOPING / NO OVERLAP ===")
# critical: royal and cinema47 should not redefine bare .v21-face HUD in conflicting absolute positions globally
for name, css in [("v47", css47), ("royal", css48), ("cinema-old", cinema_old)]:
    bare_v21 = len(re.findall(r"(?m)^\s*\.v21-face[^{]*\{", css))
    cin = css.count(".cin47")
    royal = css.count(".royal48")
    ka = css.count(".ka-card")
    print(f"{name}: .cin47={cin} .royal48={royal} .ka-card={ka} bare-.v21-face-rules={bare_v21}")

# ensure royal frame is absolute inside .cin47/.royal48 only
print("royal frame selector scoped", ".royal48-frame" in css48 and ".cin47" in css48)
print("cin47 position relative", "position:relative" in css47)
print("royal48-frame absolute", "royal48-frame" in css48 and "position:absolute" in css48)

print("\n=== ASSETS ===")
frames = list((GAME / "assets/v48/frames").glob("*.svg"))
icons = list((GAME / "assets/v48/icons").glob("*.svg"))
maps = list((GAME / "assets/v48/maps").glob("*"))
rec = list((GAME / "assets/v47/recovered").glob("*.webp"))
print("frames", len(frames), "icons", len(icons), "maps", len(maps), "recovered", len(rec))

print("\n=== SYNTAX ===")
for rel in [
    "src/v40/app.js",
    "src/v40/engine.js",
    "src/v47/cards.js",
    "src/v47/experience.js",
    "src/v48/map.js",
]:
    r = subprocess.run(["node", "--check", str(GAME / rel)], capture_output=True, text=True)
    print(rel, "OK" if r.returncode == 0 else r.stderr[:200])
