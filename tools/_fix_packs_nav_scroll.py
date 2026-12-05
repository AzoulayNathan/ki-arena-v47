# -*- coding: utf-8 -*-
from pathlib import Path
import re, shutil, subprocess, hashlib

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
app_p = V44 / "src/v40/app.js"
app = app_p.read_text(encoding="utf-8")

# Find all pack images in V44 tree
packs = [p for p in V44.rglob("pack-*.webp") if p.is_file()]
lines = []
for p in sorted(packs, key=lambda x: -x.stat().st_size):
    lines.append(f"{p.stat().st_size:8d} {hashlib.md5(p.read_bytes()).hexdigest()[:8]} {p.relative_to(V44)}")
(OUT / "_all_packs_in_v44.txt").write_text("\n".join(lines), encoding="utf-8")
print("pack files", len(packs))
print("\n".join(lines[:30]))

# Also pack.png / pack.jpg
extra = list(V44.rglob("*pack*closed*")) + list(V44.rglob("*booster*"))
print("extra", len(extra))

# Fix mode-preview: always render then scroll (navigate already renders)
# Fix: when home->modes, scroll after short delay
old = "a==='mode-preview'){S.mode=el.dataset.mode;if(S.page==='home')navigate('modes');else{save();render()}requestAnimationFrame(()=>{const t=document.querySelector('.mode-focus');t?.scrollIntoView({behavior:'smooth',block:'center'});});return}"
new = (
    "a==='mode-preview'){S.mode=el.dataset.mode;"
    "if(S.page==='home')navigate('modes');else{save();render()}"
    "setTimeout(()=>{const t=document.querySelector('.mode-focus,.world-detail,.setup-panel');"
    "t?.scrollIntoView({behavior:'smooth',block:'center'});},60);return}"
)
if old in app:
    app = app.replace(old, new, 1)
    print("mode scroll delay ok")
else:
    # try partial
    if "a==='mode-preview')" in app and "setTimeout(()=>{const t=document.querySelector('.mode-focus" not in app:
        app = app.replace(
            "requestAnimationFrame(()=>{const t=document.querySelector('.mode-focus');t?.scrollIntoView({behavior:'smooth',block:'center'});});return}if(a==='mode-filter')",
            "setTimeout(()=>{const t=document.querySelector('.mode-focus,.world-detail,.setup-panel');t?.scrollIntoView({behavior:'smooth',block:'center'});},60);return}if(a==='mode-filter')",
            1,
        )
        print("mode scroll delay flex")

# same for world
app = app.replace(
    "requestAnimationFrame(()=>{const t=document.querySelector('.world-detail,.setup-panel,.mode-focus');t?.scrollIntoView({behavior:'smooth',block:'center'});});return}if(a==='mode-preview')",
    "setTimeout(()=>{const t=document.querySelector('.world-detail,.setup-panel,.mode-focus');t?.scrollIntoView({behavior:'smooth',block:'center'});},60);return}if(a==='mode-preview')",
    1,
)

# setup world checkbox should also scroll
# when clicking setup-world - find handler
if "world-check" in app:
    m = re.search(r"world-check|data-world-check", app)
    print("world-check", m.start() if m else None)

# Copy largest alternate packs from within V44 if worlds packs are weak duplicates
# Group by world
from collections import defaultdict
by_world = defaultdict(list)
for p in packs:
    parts = p.parts
    for w in ["berserk", "db", "hxh", "jojo", "naruto", "onepiece"]:
        if w in parts:
            by_world[w].append(p)

for w, files in by_world.items():
    closed = [f for f in files if "closed" in f.name]
    opened = [f for f in files if "open" in f.name]
    for kind, group in [("pack-closed.webp", closed), ("pack-open.webp", opened)]:
        if not group:
            continue
        best = max(group, key=lambda f: f.stat().st_size)
        dst = V44 / "assets/worlds" / w / kind
        if best.resolve() != dst.resolve() and best.stat().st_size > dst.stat().st_size + 2000:
            shutil.copy2(best, dst)
            print("copied", best.relative_to(V44), "->", dst.relative_to(V44), best.stat().st_size)

app_p.write_text(app, encoding="utf-8")
r = subprocess.run(["node", "--check", str(app_p)], capture_output=True, text=True)
print("syntax", r.returncode, (r.stderr or "OK")[:200])
