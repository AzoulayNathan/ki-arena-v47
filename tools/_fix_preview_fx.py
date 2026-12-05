# -*- coding: utf-8 -*-
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
app_path = G / "src/v40/app.js"
app = app_path.read_text(encoding="utf-8")
app2 = app.replace("const fam=t.dataset.fx||'punch'", "const fam=el.dataset.fx||'punch'")
# also fix host=t if present
app2 = app2.replace("const host=t;", "const host=el;")
app2 = app2.replace("animate47(fake,host,host,", "animate47(fake,el,el,")
if app2 == app:
    print("no change? checking...")
    print("t.dataset.fx count", app.count("t.dataset.fx"))
    print("el.dataset.fx count", app.count("el.dataset.fx"))
else:
    app_path.write_text(app2, encoding="utf-8")
    print("fixed preview-fx to use el")

# object-art format
oa = (G / "src/v43/object-art.js").read_text(encoding="utf-8")
print("head:", oa[:500])
paths = re.findall(r'"path"\s*:\s*"([^"]+)"', oa)
if not paths:
    paths = re.findall(r"path:\s*'([^']+)'", oa)
if not paths:
    paths = re.findall(r'path:\s*"([^"]+)"', oa)
print("paths", len(paths))
ok = sum(1 for p in paths if (G / p).exists())
print("ok/miss", ok, len(paths) - ok)
if paths:
    print("sample", paths[0], "exists", (G / paths[0]).exists())

# Ensure cue function complete (not truncated)
app = app_path.read_text(encoding="utf-8")
i = app.find("function cue(type)")
print("cue snippet:", app[i : i + 700])
