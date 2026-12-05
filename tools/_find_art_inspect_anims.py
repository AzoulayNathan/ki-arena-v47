# -*- coding: utf-8 -*-
from pathlib import Path
import re

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
out = V44 / "data/REPORTS_V44"

app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
art = (V44 / "src/v40/art.js").read_text(encoding="utf-8") if (V44 / "src/v40/art.js").exists() else ""

# artCaption / status
for src, name in [(art, "art.js"), (app, "app.js")]:
    for pat in ["artCaption", "artStatus", "ORIGINAL", "non canon", "Illustration", "palier", "Palier"]:
        if pat.lower() in src.lower():
            for m in re.finditer(re.escape(pat), src, re.I):
                i = m.start()
                snippet = src[max(0, i - 80) : i + 160].replace("\n", " ")
                (out / f"_snip_{name}_{pat[:12]}.txt").write_text(snippet, encoding="utf-8")

# inspect / modal close / inventory
for pat in ["inspect", "modal", "inventory", "sac", "close-inspect", "data-action=\"close\"", "page=\"collection\"", "back"]:
    idxs = [m.start() for m in re.finditer(pat, app)]
    print(pat, len(idxs))

# find click handlers for inspect close
i = app.find("inspect")
# action handlers
m = re.search(r"function (?:onClick|handle|click|act)\(", app)
print("handler", m.group(0) if m else None)
# look for action==
actions = re.findall(r"case ['\"]([a-z0-9-]+)['\"]", app)
print("cases", actions[:40], "total", len(actions))
if "action===" in app or "action==" in app:
    # dataset.action switch
    for m in re.finditer(r"if\(action===['\"]([^'\"]+)['\"]\)", app):
        pass
    acts = re.findall(r"action===['\"]([^'\"]+)['\"]", app)
    print("action===", acts[:50])

# animations
css = (V44 / "src/v40/game.css").read_text(encoding="utf-8")
for pat in ["attack", "anim", "hit", "slash", "impact", "battle", "@keyframes"]:
    print("css", pat, css.lower().count(pat.lower()))

# engine battle anims
eng = (V44 / "src/v40/engine.js").read_text(encoding="utf-8")
for pat in ["anim", "attackFx", "fx", "impact", "sceneCue", "battleHold"]:
    print("eng", pat, len(re.findall(pat, eng, re.I)))

print("artCaption43 in app", "artCaption43" in app)
print("artStatus43", "artStatus43" in app)
if art:
    print("art.js funcs", re.findall(r"export function (\w+)", art)[:20])
    # write artCaption function
    i = art.find("function artCaption")
    if i < 0:
        i = art.find("artCaption")
    (out / "_art_caption.js").write_text(art[i : i + 800] if i >= 0 else "none", encoding="utf-8")
    i = art.find("function artStatus")
    if i < 0:
        i = art.find("artStatus")
    (out / "_art_status.js").write_text(art[i : i + 800] if i >= 0 else "none", encoding="utf-8")
