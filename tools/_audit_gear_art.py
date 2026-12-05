# -*- coding: utf-8 -*-
from pathlib import Path
import re
import json

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")

# Parse OBJECT_ART
oa = (G / "src/v43/object-art.js").read_text(encoding="utf-8", errors="ignore")
# keys like "ID":{"path":"..."}
keys = re.findall(r'"(BERSERK|DB|ONEPIECE|NARUTO|HXH|JOJO):[^"]+"\s*:\s*\{', oa)
paths = re.findall(r'"path"\s*:\s*"([^"]+)"', oa)
print("OBJECT_ART ids", len(keys), "paths", len(paths))
missing_files = 0
ok_files = 0
for p in paths[:50]:
    pass
for p in paths:
    fp = G / p.replace("\\", "/")
    if fp.exists():
        ok_files += 1
    else:
        missing_files += 1
print("object art files ok", ok_files, "missing on disk", missing_files)

# Catalog items count via engine/catalog
# Look for items in data files
for pat in ["**/items*.json", "**/gear*.json", "**/objects*.json", "**/catalogue*.json"]:
    hits = list(G.glob(pat))
    if hits:
        print("data", hits[:5])

# Approved / recovered
for name in ["approved-images.js", "recovered-art.js"]:
    for p in G.rglob(name):
        t = p.read_text(encoding="utf-8", errors="ignore")
        print(p.relative_to(G), "path entries", t.count('"path"'))

# Sample missing-object usage and v45 gear
v45 = list((G / "assets").rglob("*gear*"))[:20]
print("gear asset samples", [str(x.relative_to(G)) for x in v45])
obj_assets = list((G / "assets").rglob("*object*"))[:30]
print("object assets", len(list((G/"assets").rglob("*.webp"))), "webp total under assets")
# v43 objects folder
for d in [G/"assets/v43", G/"assets/v45", G/"assets/objects", G/"assets/gear"]:
    if d.exists():
        files=list(d.rglob("*.*"))
        print(d.name, "files", len(files))

# Find external design packs
from pathlib import Path as P
downloads = P(r"C:\Users\User\Downloads")
packs = [p for p in downloads.iterdir() if p.is_dir() and re.search(r"CARD|GEAR|OBJECT|V45|DESIGN|CREATOR", p.name, re.I)]
print("candidate packs", [p.name for p in packs[:40]])
