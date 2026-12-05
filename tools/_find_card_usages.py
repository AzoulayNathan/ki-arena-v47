# -*- coding: utf-8 -*-
from pathlib import Path
import re
app = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js").read_text(encoding="utf-8")
out = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\data\REPORTS_V44")

# All card( call sites with surrounding 80 chars
sites = []
for m in re.finditer(r"\$\{card\(|[^a-zA-Z]card\(", app):
    i = m.start()
    sites.append(app[max(0,i-60):i+100].replace("\n"," "))
(out/"_card_sites.txt").write_text("\n".join(f"{n}: {s}" for n,s in enumerate(sites)), encoding="utf-8")
print("card sites", len(sites))

# modalMarkup function
i = app.find("function modalMarkup")
if i < 0:
    i = app.find("modalMarkup=")
(out/"_modal_markup.js").write_text(app[i:i+3500] if i>=0 else "none", encoding="utf-8")
print("modalMarkup", i)

# close action context
i = app.find("a==='close'")
(out/"_close_ctx.js").write_text(app[i-80:i+400], encoding="utf-8")

# artCaption usage
i = app.find("artCaption43(")
(out/"_artcap_use.js").write_text(app[i-200:i+300], encoding="utf-8")

# battle tick / damage
for pat in ["damage-rise", "classList.add", "fx-layer", "sceneCue", "paintCombat", "tickBattle", "battleTick", "applyHit"]:
    print(pat, app.find(pat), app.count(pat))

i = app.find("function tick")
(out/"_tick.js").write_text(app[i:i+2000] if i>=0 else "none", encoding="utf-8")
i = app.find("fx-layer")
(out/"_fx_layer.js").write_text(app[max(0,i-100):i+500] if i>=0 else "none", encoding="utf-8")

# Compare V28 cardMarkup return start
v28 = Path(r"C:\Users\User\Downloads\KI_ARENA_V28_EXTRACT\KI_ARENA_V28\src\v21\cards.js").read_text(encoding="utf-8")
v44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v21\cards.js").read_text(encoding="utf-8")
# extract return markup prefix
def ret(s):
    m = re.search(r"return '<span class=\"v19-face", s)
    return s[m.start():m.start()+500] if m else "no"
(out/"_cmp_markup_v28.txt").write_text(ret(v28), encoding="utf-8")
(out/"_cmp_markup_v44.txt").write_text(ret(v44), encoding="utf-8")

# rebuild face bundle from V28 instead of V30
print("done")
