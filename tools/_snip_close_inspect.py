# -*- coding: utf-8 -*-
from pathlib import Path
import re
app = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js").read_text(encoding="utf-8")
out = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\data\REPORTS_V44")

# close / modal-background actions
for pat in ["a==='close'", "a==='modal-background'", "a==='modal-close'", "showInspect(", "function showInspect", "artCaption43", "function inventory", "type:'inventory'", "type:'inspect'"]:
    print(pat, app.find(pat))

for pat in ["a==='close'", "a==='modal-background'", "showInspect(el", "artCaption43("]:
    i = 0
    while True:
        j = app.find(pat, i)
        if j < 0:
            break
        (out / f"_ctx_{pat.replace('=','').replace(chr(39),'')[:20]}_{j}.txt").write_text(app[j-100:j+350], encoding="utf-8")
        print("wrote", pat, j)
        i = j + 1
        if i > j + 5 and len(list(out.glob(f"_ctx_{pat.replace('=','').replace(chr(39),'')[:20]}_*.txt"))) > 3:
            break

# function modal markup
i = app.find("function modal(")
if i < 0:
    # maybe const modalHtml or function drawModal - search modal={type
    i = app.find("modal?.type")
    if i < 0:
        i = app.find("modal.type")
print("modal type usage", i)
(out / "_modal_type_ctx.js").write_text(app[i-200:i+2000] if i>=0 else "none", encoding="utf-8")

# Find where modal HTML is built
for m in re.finditer(r"modal\?\.type==='([^']+)'|modal\.type==='([^']+)'|type==='(inspect|inventory|settings|retire)'", app):
    print("modal branch", m.group(0), m.start())

# inventory function
i = app.find("function inventory(")
j = app.find("\nfunction ", i+1) if i>=0 else -1
(out / "_inventory_fn.js").write_text(app[i:j] if i>=0 else "none", encoding="utf-8")
print("inventory fn", i, "len", (j-i) if i>=0 else 0)

# reveal / battle paint
i = app.find("function showReveal")
(out / "_show_reveal.js").write_text(app[i:i+1200] if i>=0 else "none", encoding="utf-8")
i = app.find("function paintBattle")
if i < 0:
    i = app.find("battleHold")
(out / "_battle_paint.js").write_text(app[i:i+2500] if i>=0 else "none", encoding="utf-8")

# V28 arcade face vs V44 - hash compare
import hashlib
v28 = Path(r"C:\Users\User\Downloads\KI_ARENA_V28_EXTRACT\KI_ARENA_V28\src\v21\arcade.css").read_bytes()
v44a = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v21\arcade.css").read_bytes() if Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v21\arcade.css").exists() else b""
print("arcade hash v28", hashlib.sha1(v28).hexdigest()[:12], "v44", hashlib.sha1(v44a).hexdigest()[:12] if v44a else None, "same", v28==v44a)

v28c = Path(r"C:\Users\User\Downloads\KI_ARENA_V28_EXTRACT\KI_ARENA_V28\src\v21\cards.js").read_text(encoding="utf-8")
v44c = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v21\cards.js").read_text(encoding="utf-8")
print("cards.js same", v28c==v44c, "v28", len(v28c), "v44", len(v44c))
# Does V28 have 5 or 7 rarities?
print("v28 rarities", "super_rare" in v28c, "divine" in v28c, "TIERS7" in v28c)
