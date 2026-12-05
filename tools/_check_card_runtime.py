# Quick syntax/import sanity for cards pipeline
from pathlib import Path
import re

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
issues = []

# cards.js imports
cj = (V44 / "src/v21/cards.js").read_text(encoding="utf-8")
for mod in [
    "../v22/equipment-art.js",
    "./reviewed-art.js",
    "./finish.js",
    "../v19/media.js",
    "../v19/card-spec.js",
]:
    p = (V44 / "src/v21" / mod).resolve() if not mod.startswith("..") else (V44 / "src/v21").joinpath(mod).resolve()
    # resolve relative from cards.js dir
    p = (V44 / "src/v21" / Path(mod)).resolve()
    if not p.exists():
        # try normalize
        p = (V44 / "src" / Path(mod.replace("../", ""))).resolve() if mod.startswith("../") else p
    # better:
    p = (V44 / "src/v21" / mod).resolve()
    if not p.exists():
        issues.append(f"missing import target {mod} -> {p}")

# media exports used
media = (V44 / "src/v19/media.js").read_text(encoding="utf-8")
for name in ["rawPortraitUrl", "cardArtFallbackChain", "equipmentArtUrl", "asset"]:
    if f"function {name}" not in media and f"export function {name}" not in media and f"export {{{name}" not in media:
        # also export {a,b}
        if not re.search(rf"\b{name}\b", media):
            issues.append(f"media missing {name}")
        else:
            pass

# finish exports
fin = (V44 / "src/v21/finish.js").read_text(encoding="utf-8")
for name in ["plainFinish", "dropFinish"]:
    if name not in fin:
        issues.append(f"finish missing {name}")

# app card shell CSS
css = (V44 / "src/v44/cards.css").read_text(encoding="utf-8")
if ".v44-card-shell" not in css:
    # add minimal shell styles
    css += """
.v44-card-shell{position:relative;width:100%;display:block}
.v44-card-shell.compact{max-width:140px}
.v44-card-shell .card-level{
  position:absolute;right:8px;top:8px;z-index:8;
  background:#0c1218cc;color:#f0e2c4;border:1px solid #c9b08966;
  border-radius:999px;padding:2px 8px;font-size:.75rem;
}
.v44-card-shell[data-action="inspect"]{cursor:pointer}
"""
    (V44 / "src/v44/cards.css").write_text(css, encoding="utf-8")
    print("added shell css")

app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
# Ensure import is first and valid
if not app.startswith("import {cardMarkup21"):
    issues.append("import not at top: " + app[:80])

print("issues", issues or "none")
# print worlds/setup buttons
for label, needle in [
    ("worlds jouer", "data-page=\"modes\""),
    ("setup", "new-run"),
    ("modes", "start-mode"),
]:
    idxs = [m.start() for m in re.finditer(re.escape(needle), app)]
    for i in idxs[:3]:
        print(label, app[max(0, i - 70) : i + 50].replace("\n", " "))
