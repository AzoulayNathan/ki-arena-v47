#!/usr/bin/env python3
from pathlib import Path

p = Path(__file__).resolve().parents[1] / "src" / "v40" / "app.js"
t = p.read_text(encoding="utf-8")
orig = t

# data-face attribute on card markup
needle = 'return `<article class="card r-${rarity} f-${finish} ${gear?\'gear-card\':\'\'} ${compact?\'compact\':\'\'} ${cls}"'
if 'data-face="tmpl33-v44"' not in t and needle in t:
    t = t.replace(
        needle,
        'return `<article class="card r-${rarity} f-${finish} ${gear?\'gear-card\':\'\'} ${compact?\'compact\':\'\'} ${cls}" data-face="tmpl33-v44"',
        1,
    )

# Reveal ~2.1s (synced with CSS reveal-duration)
t = t.replace(
    "revealTimer=setTimeout(()=>{reveal=null;render()},S.settings.motion?2300:650)",
    "revealTimer=setTimeout(()=>{reveal=null;render()},S.settings.motion?2100:650)",
)

# Map nodes: add data-kind for CSS hooks
old_node = 'return `<button class="map-node ${open?\'reachable\':\'\'} ${past?\'visited\':\'\'} ${n.kind===\'boss\'?\'boss\':\'\'}" style="left:${(120+n.lane*220)/680*100}%;top:${110+(9-n.row)*105}px" data-action="node" data-id="${n.id}"'
new_node = 'return `<button class="map-node ${open?\'reachable\':\'\'} ${past?\'visited\':\'\'} ${n.kind===\'boss\'?\'boss\':\'\'} ${n.kind}" style="left:${(120+n.lane*220)/680*100}%;top:${110+(9-n.row)*105}px" data-action="node" data-id="${n.id}" data-kind="${n.kind}"'
if old_node in t and 'data-kind="${n.kind}"' not in t:
    t = t.replace(old_node, new_node, 1)

# Draft→map micro transition cue: toast when phase becomes map after choose (optional light touch)
# Ensure draft-choose still blocked while reveal (already: if reveal return)

if t == orig:
    print("no changes applied — check needles")
    # debug
    print("has data-face", 'data-face="tmpl33-v44"' in t)
    print("reveal snippet", "2300" in t, "2100" in t)
    i = t.find("class=\"map-node")
    print("map-node sample", repr(t[i : i + 220]))
else:
    p.write_text(t, encoding="utf-8")
    print("patched app.js", "delta", len(t) - len(orig))
