# -*- coding: utf-8 -*-
from pathlib import Path
import shutil, re, json, subprocess

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
src = V44 / "src/v44/object-art.js"
dst = V44 / "src/v43/object-art.js"
bak = OUT / "object-art.js.mangled.bak"

# Backup mangled
shutil.copy2(dst, bak)
print("backed mangled to", bak, bak.stat().st_size)

# Prefer clean v44 copy
clean = src.read_text(encoding="utf-8")
print("clean ORIGINAL", clean.count("ORIGINAL_DESIGNED"), "v43/objects", clean.count("assets/v43/objects"))
print("clean path ok sample", "060e20931699398376cb" in clean)

# Also compare JSON report
js = json.loads((OUT / "object-art.json").read_text(encoding="utf-8"))
print("json keys", len(js) if isinstance(js, dict) else type(js))

# Restore clean file
dst.write_text(clean, encoding="utf-8")
print("restored v43/object-art.js from v44 copy")

# Verify no mangled path:'
oa = dst.read_text(encoding="utf-8")
print("mangled path:' count", oa.count("path:'"))
print("status:'OK' count", oa.count("status:'OK'"))
print("ORIGINAL_DESIGNED", oa.count("ORIGINAL_DESIGNED"))

# Verify original assets exist for sample
m = re.search(r'"DB:db-arme-epee-z"\s*:\s*\{[^}]+\}', oa)
print("epee", m.group(0)[:200] if m else "MISS")
if m:
    pm = re.search(r'"path"\s*:\s*"([^"]+)"', m.group(0))
    if pm:
        p = V44 / pm.group(1)
        print("file", p.exists(), p.stat().st_size if p.exists() else 0)

# media.js should still prefer OBJECT_ART path - good, originals will show
r = subprocess.run(["node", "--check", str(V44 / "src/v19/media.js")], capture_output=True, text=True)
print("media syntax", r.returncode)

# Re-run quick audit path check with correct regex
paths = re.findall(r'"path"\s*:\s*"([^"]+)"', oa)
exist = sum(1 for p in paths if (V44 / p).exists() and (V44 / p).stat().st_size > 1500)
print("paths", len(paths), "exist", exist)

# Pack preview fix in app - verify pack-open
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
packs = app[app.find("function packs") : app.find("function packs") + 1800]
print("pack-open in packs", "pack-open" in packs)

# Start server if not running
import socket
s = socket.socket()
try:
    s.connect(("127.0.0.1", 8844))
    s.close()
    print("server already up :8844")
except Exception:
    print("need server")
