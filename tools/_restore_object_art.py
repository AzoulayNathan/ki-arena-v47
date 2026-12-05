# -*- coding: utf-8 -*-
from pathlib import Path
import re, json

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
oa_p = V44 / "src/v43/object-art.js"
oa = oa_p.read_text(encoding="utf-8")

d = V44 / "assets/v44/original"
print("original dir", d.exists(), len(list(d.glob('*'))) if d.exists() else 0)
print("ORIGINAL_DESIGNED", oa.count("ORIGINAL_DESIGNED"))
print("v44/original refs", oa.count("assets/v44/original"))
print("v43/objects refs", oa.count("assets/v43/objects"))
print("status OK", oa.count("status:'OK'"))

# The rescrape mangled entries by appending status:'OK' and replacing path.
# Recover: for entries that still contain ORIGINAL_DESIGNED note OR dual status,
# restore path from assets/v44/original/XXX if present in body as leftover,
# or from note that path was replaced.

# Pattern of mangled body:
# "path":"assets/v43/objects/....webp", ... "status":"ORIGINAL_DESIGNED", ... status:'OK'
# OR path changed but ORIGINAL_DESIGNED status string remains

# Better approach: find agent store / transcript backup, or reconstruct from
# assets/v44/original filenames mapped via previous scrap reports.

# Check if original files exist and if we can map from design manifest
manifest_candidates = list((V44 / "data").rglob("*original*")) + list((V44 / "data").rglob("*object*art*"))
print("manifests", [str(p.relative_to(V44)) for p in manifest_candidates[:30]])

# Look for backup copies of object-art.js anywhere
backs = list(V44.rglob("object-art.js*")) + list(Path(r"C:\Users\User\Downloads").glob("**/object-art.js"))
print("object-art copies", len(backs))
for b in backs[:10]:
    print(" ", b, b.stat().st_size)

# Check REPORTS for previous object-art dump
for p in OUT.glob("*"):
    if "object" in p.name.lower() or "oa_" in p.name.lower():
        print("report", p.name, p.stat().st_size)

# Clean duplicate status:'OK' that was appended after ORIGINAL_DESIGNED
oa2 = re.sub(r'(,"status":"ORIGINAL_DESIGNED"[^}]*?),status:\'OK\'', r"\1", oa)
oa2 = re.sub(r'(status:"ORIGINAL_DESIGNED"[^}]*?),status:\'OK\'', r"\1", oa2)
# Also fix cases where path was changed to v43/objects but ORIGINAL_DESIGNED remains
# We need original path - search in agent stores?

# Try to find in compaction / agent store
store = Path(r"C:\Users\User\AppData\Local\Cursor\AgentStores\cursor_agent_stores\a94511a6-26da-4d29-be7f-1bf12a558771\files")
hits = list(store.rglob("*object-art*")) if store.exists() else []
print("store hits", hits[:10])

# Another approach: list assets/v44/original and a mapping file
orig_files = list(d.glob("*.webp")) if d.exists() else []
print("orig webp", len(orig_files))

# Check EQUIPMENT_ART or design maps
for name in ["EQUIPMENT_ART", "design-original", "object_art", "OBJECT_ART"]:
    for p in V44.rglob(f"*{name}*"):
        if p.is_file() and p.suffix in {".js", ".json", ".csv"}:
            print("cand", p.relative_to(V44), p.stat().st_size)

# If path still contains original hash in note... unlikely.

# Look at git in parent
import subprocess
r = subprocess.run(["git", "-C", str(V44), "status"], capture_output=True, text=True)
print("git", r.returncode, (r.stdout or r.stderr)[:200])

# Search Downloads for another KI_ARENA with object-art
for root in [
    Path(r"C:\Users\User\Downloads\KI_ARENA_V43"),
    Path(r"C:\Users\User\Downloads\KI_ARENA_V42"),
    Path(r"C:\Users\User\Downloads\KI_ARENA_V40"),
]:
    p = list(root.rglob("object-art.js")) if root.exists() else []
    if p:
        print("found alt", p[0], p[0].stat().st_size)

# Write cleaned version at least (remove duplicate status)
if oa2 != oa:
    oa_p.write_text(oa2, encoding="utf-8")
    print("cleaned duplicate status")
else:
    print("no dup status pattern")

# Dump one current entry for epee-z
m = re.search(r"['\"]DB:db-arme-epee-z['\"]\s*:\s*\{[^}]+\}", oa2)
(OUT / "_oa_epee_now.txt").write_text(m.group(0) if m else "MISS", encoding="utf-8")
print(m.group(0)[:300] if m else "MISS")
