# -*- coding: utf-8 -*-
from pathlib import Path
import re

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
out = V44 / "data/REPORTS_V44"
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")

for name in ["modalView", "showInspect", "function modal", "inventoryReturn", "reveal"]:
    i = app.find(name)
    print(name, i)

# Extract showInspect
i = app.find("function showInspect")
j = app.find("\nfunction ", i + 1) if i >= 0 else -1
(out / "_show_inspect.js").write_text(app[i:j] if i >= 0 else "none", encoding="utf-8")

i = app.find("function modal")
# might be modal= or function modalHtml
for pat in ["function modal(", "function modalView(", "function drawModal(", "modal&&", "modal===", "modal=="]:
    print(pat, app.count(pat))

# Extract around modal rendering in render/shell
i = app.find("modal?")
if i < 0:
    i = app.find("modal&&")
(out / "_modal_render.js").write_text(app[i : i + 1500] if i >= 0 else "none", encoding="utf-8")

# click actions involving inspect/close/inventory
click = (out / "_click_handler.js").read_text(encoding="utf-8")
for line_pat in ["inspect", "close", "inventory", "sac", "backdrop", "Escape"]:
    print("click has", line_pat, line_pat in click)

# Find full click handler more completely - from addEventListener to next major
i = app.find("addEventListener('click'")
# find matching end roughly 15k
(out / "_click_full.js").write_text(app[i : i + 12000], encoding="utf-8")

# V28 mystery + card
v28cards = Path(r"C:\Users\User\Downloads\KI_ARENA_V28_EXTRACT\KI_ARENA_V28\src\v21\cards.js").read_text(encoding="utf-8")
(out / "_v28_cards.js").write_text(v28cards, encoding="utf-8")
print("v28 cards len", len(v28cards))

# V28 mystery in ui
ui = Path(r"C:\Users\User\Downloads\KI_ARENA_V28_EXTRACT\KI_ARENA_V28\src\v19\ui.js").read_text(encoding="utf-8")
for m in re.finditer(r".{0,40}myst[eè]re.{0,200}", ui, re.I):
    (out / "_v28_mystery_snip.txt").write_text(m.group(0), encoding="utf-8")
    print("mystery snip found")
    break
# also hidden card
for m in re.finditer(r"hidden.{0,120}face|mystery|v21-mystery|carte myst", ui, re.I):
    pass
idxs = [m.start() for m in re.finditer(r"myst", ui, re.I)]
print("myst count", len(idxs))
if idxs:
    (out / "_v28_mystery_ctx.txt").write_text("\n---\n".join(ui[i-60:i+200] for i in idxs[:8]), encoding="utf-8")

# power function
eng = (V44 / "src/v40/engine.js").read_text(encoding="utf-8")
i = eng.find("function power")
if i < 0:
    i = eng.find("power=")
(out / "_power_fn.js").write_text(eng[i : i + 400] if i >= 0 else "none", encoding="utf-8")

# battle anims in app
for pat in ["sceneCue", "battleHold", "attack", "hit", "anim", "keyframes", "combatToast", "fx-hit"]:
    print("app", pat, len(re.findall(pat, app, re.I)))

# game.css keyframes names
css = (V44 / "src/v40/game.css").read_text(encoding="utf-8")
print("keyframes", re.findall(r"@keyframes\s+([\w-]+)", css))
print("battle classes", re.findall(r"\.(battle[\w-]*|hit[\w-]*|attack[\w-]*|strike[\w-]*)", css)[:40])
