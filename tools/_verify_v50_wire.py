# -*- coding: utf-8 -*-
from pathlib import Path
import re
import subprocess

files = [
    r"C:/Users/User/Downloads/KI_ARENA_V44/KI_ARENA_V44/src/v40/app.js",
    r"C:/Users/User/Downloads/KI_ARENA_V44/KI_ARENA_V44/src/v50/audio.js",
    r"C:/Users/User/Downloads/KI_ARENA_V44/KI_ARENA_V44/src/v50/visual.js",
    r"C:/Users/User/Downloads/KI_ARENA_V44/KI_ARENA_V44/src/v50/profiles.js",
    r"C:/Users/User/Downloads/KI_ARENA_V44/KI_ARENA_V44/src/v49/art-review.js",
    r"C:/Users/User/Downloads/KI_ARENA_V44/KI_ARENA_V44/src/v49/combat.js",
]
for f in files:
    r = subprocess.run(["node", "--check", f], capture_output=True, text=True)
    print(f"check {Path(f).name}:", "OK" if r.returncode == 0 else r.stderr)

app = Path(files[0]).read_text(encoding="utf-8")
print("animate50", app.count("animate50("))
print("sfx50", app.count("sfx50("))
print("soundtrack50", app.count("soundtrack50("))
print("resumeAudio50", app.count("resumeAudio50"))
print("v14-mystery", "v14-mystery" in app)
print("mystery-blurred", "mystery-blurred" in app)
print("offer-inspect", app.count('data-action="offer-inspect"'))
m = re.search(r"const speed=S\.settings\.speed[\s\S]{0,500}", app)
print("battle block:\n", m.group(0) if m else "MISSING")
# Check extraTargets is defined before use
idx = app.find("animate50(e,actor,target,profile")
if idx > 0:
    window = app[max(0, idx - 800) : idx + 120]
    print("extraTargets defined nearby?", "extraTargets" in window)
    print("context:\n", window[-500:])

# index
html = Path(r"C:/Users/User/Downloads/KI_ARENA_V44/KI_ARENA_V44/index.html").read_text(encoding="utf-8")
print("index combat.css", "v50/combat.css" in html, "v50a" in html)
print("audio files", len(list(Path(r"C:/Users/User/Downloads/KI_ARENA_V44/KI_ARENA_V44/assets/v50/audio").glob("*"))))
