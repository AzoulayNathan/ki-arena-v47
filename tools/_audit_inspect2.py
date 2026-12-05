# -*- coding: utf-8 -*-
from pathlib import Path
import re

app = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js").read_text(encoding="utf-8")

print("=== draft-offers chunk ===")
m = re.search(r"draft-offers[\s\S]{0,900}", app)
print(m.group(0) if m else "missing")

print("\n=== offer / card-hit ===")
for pat in ["card-hit", "data-action=\"draft", "data-index", "showInspect", "a==='inspect'"]:
    print(pat, app.count(pat))

m = re.search(r"a==='inspect'[\s\S]{0,500}", app)
print("\ninspect handler:\n", m.group(0) if m else "missing")

m = re.search(r"a==='draft-select'[\s\S]{0,400}|a==='select-offer'[\s\S]{0,400}|dataset\.index[\s\S]{0,300}", app)
print("\nselect:\n", m.group(0)[:500] if m else "missing")

# collection
m = re.search(r"function collection\([\s\S]{0,2000}", app)
print("\ncollection:\n", (m.group(0) if m else "missing")[:1500])

# modal css opacity/size
css = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\game.css").read_text(encoding="utf-8")
# extract modal rules - minified maybe
for key in [".modal-backdrop", ".modal{", ".modal ", ".inspect-layout", ".v44-card-shell{", ".cin47{"]:
    i = css.find(key)
    print(f"\nCSS {key} at {i}")
    if i >= 0:
        print(css[i : i + 350])

royal = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v48\royal.css").read_text(encoding="utf-8")
print("\nroyal inspect?", "inspect" in royal)
print("royal cin47 height rules sample:")
for m in re.finditer(r"[^{}]*inspect[^{}]*\{[^}]*\}", royal):
    print(m.group(0)[:300])

# Check if .draft-offers .cin47 aspect rules break modal cards globally via too-broad selectors
print("\n=== overly broad art/shell rules in royal ===")
for m in re.finditer(r"[^{}]*v44-card-shell[^{}]*\{[^}]*\}", royal):
    print(m.group(0)[:250])
    print("---")
