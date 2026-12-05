# -*- coding: utf-8 -*-
"""List missing crate/equip/portrait assets and card art quality issues."""
from pathlib import Path
import json, re, hashlib

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
OUT.mkdir(parents=True, exist_ok=True)

# Load catalog data sources
data_files = list((V44 / "data").rglob("*.json")) + list((V44 / "src").rglob("*catalog*"))
print("data files sample", [str(p.relative_to(V44)) for p in data_files[:30]])

# Find how art paths are resolved
art_js = (V44 / "src/v40/art.js").read_text(encoding="utf-8")
(OUT / "_art_js.js").write_text(art_js, encoding="utf-8")

# cards.js / catalog
for name in ["cards.js", "catalog.js", "data.js", "registry.js"]:
    hits = list(V44.rglob(name))
    for h in hits[:5]:
        if "node_modules" in str(h):
            continue
        print("found", h.relative_to(V44), h.stat().st_size)

# Scan equipment image folders
equip_roots = [
    V44 / "assets/equipment",
    V44 / "assets/items",
    V44 / "assets/relics",
    V44 / "assets/v25/equipment",
    V44 / "assets/v22/equipment",
    V44 / "assets/worlds",
]
existing = {}
for root in equip_roots:
    if not root.exists():
        continue
    for p in root.rglob("*"):
        if p.suffix.lower() in {".webp", ".png", ".jpg", ".jpeg"}:
            existing[p.stem.lower()] = p

print("existing equip-like images", len(existing))

# Parse engine catalog for items/relics names
# Look in src/v40 or shared data
candidates = []
for p in V44.rglob("*.js"):
    if "node_modules" in str(p):
        continue
    t = p.read_text(encoding="utf-8", errors="ignore")
    if "category:'arme'" in t or 'category:"arme"' in t or "category:'relique'" in t:
        candidates.append(p)
print("catalog-ish", [str(c.relative_to(V44)) for c in candidates[:20]])

# Extract item ids/names from a large catalog file
item_entries = []
for p in candidates[:10]:
    t = p.read_text(encoding="utf-8", errors="ignore")
    for m in re.finditer(
        r"\{[^{}]{0,40}id:'([^']+)'[^{}]{0,120}name:'([^']+)'[^{}]{0,200}category:'([^']+)'",
        t,
    ):
        item_entries.append({"id": m.group(1), "name": m.group(2), "category": m.group(3), "file": str(p.relative_to(V44))})
    for m in re.finditer(
        r"\{[^{}]{0,40}id:\"([^\"]+)\"[^{}]{0,120}name:\"([^\"]+)\"[^{}]{0,200}category:\"([^\"]+)\"",
        t,
    ):
        item_entries.append({"id": m.group(1), "name": m.group(2), "category": m.group(3), "file": str(p.relative_to(V44))})

print("item entries", len(item_entries))

# Also try art() function usage - paths in cardMarkup
cards21 = V44 / "src/v21/cards.js"
if cards21.exists():
    t = cards21.read_text(encoding="utf-8")
    (OUT / "_cards21_art.txt").write_text(
        "\n".join(re.findall(r".{0,40}(art|portrait|img|src).{0,80}", t)[:40]),
        encoding="utf-8",
    )

# Find art() in app
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
m = re.search(r"function art\([^)]*\)\{[^}]+\}", app)
(OUT / "_art_fn.js").write_text(m.group(0) if m else "MISS", encoding="utf-8")
print("art fn", m.group(0)[:200] if m else None)

# Packs/crates checklist
worlds = ["berserk", "db", "hxh", "jojo", "naruto", "onepiece"]
pack_report = []
for w in worlds:
    for kind in ["pack-closed.webp", "pack-open.webp"]:
        p = V44 / "assets/worlds" / w / kind
        pack_report.append({
            "world": w,
            "file": kind,
            "exists": p.exists(),
            "size": p.stat().st_size if p.exists() else 0,
            "md5": hashlib.md5(p.read_bytes()).hexdigest()[:10] if p.exists() else None,
        })

(OUT / "_pack_status.json").write_text(json.dumps(pack_report, indent=2), encoding="utf-8")
print("packs ok", sum(1 for x in pack_report if x["exists"]), "/", len(pack_report))
unique = len({x["md5"] for x in pack_report if x["md5"]})
print("unique pack md5", unique)

# Portrait scan: sample first 50 hero art paths from catalog
# Look for assets/portraits or similar
portrait_dirs = [p for p in (V44 / "assets").rglob("*") if p.is_dir() and "portrait" in p.name.lower()]
print("portrait dirs", [str(p.relative_to(V44)) for p in portrait_dirs[:15]])

# Count broken/placeholder images (tiny files)
tiny = []
for p in (V44 / "assets").rglob("*"):
    if p.suffix.lower() in {".webp", ".png", ".jpg"} and p.stat().st_size < 800:
        tiny.append((str(p.relative_to(V44)), p.stat().st_size))
(OUT / "_tiny_images.json").write_text(json.dumps(tiny[:200], indent=2), encoding="utf-8")
print("tiny images", len(tiny))

(OUT / "_items_parsed.json").write_text(json.dumps(item_entries[:500], indent=2, ensure_ascii=False), encoding="utf-8")
