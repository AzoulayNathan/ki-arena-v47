# -*- coding: utf-8 -*-
from pathlib import Path
import re
import subprocess

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
P = Path(r"C:\Users\User\Downloads\KI_ARENA_V50_PATCH_COMBAT_AUDIO_EXTRACT")
app_path = G / "src/v40/app.js"
app = app_path.read_text(encoding="utf-8")
pat = (P / "src/v40/app.js").read_text(encoding="utf-8")

print("current a===page", "a==='page'" in app)
print("patch a===page", "a==='page'" in pat)

# Extract page-related handlers from patch click block
m_pat = re.search(r"if\(a==='page'\)\{[\s\S]*?return\}", pat)
m_cur_click = re.search(r"addEventListener\('click',e=>\{[\s\S]*?\}\);", app)
print("patch page handler:", m_pat.group(0) if m_pat else None)

# Find what comes after preview-fx in current
m = re.search(r"if\(a==='preview-fx'\)\{[\s\S]*?return\}if\(a==='", app)
print("after preview:", (m.group(0)[-80:] if m else "none"))

# List all a=== handlers in current click
handlers = re.findall(r"a==='([^']+)'", app[app.find("addEventListener('click'") : app.find("addEventListener('click'") + 8000])
print("handlers in click window:", handlers)

# Restore page handler before 'back' if missing
if "a==='page'" not in app:
    page_h = "if(a==='page'){navigate(el.dataset.page);return}"
    # Prefer patch version if richer
    if m_pat:
        page_h = m_pat.group(0)
    if "if(a==='back')" in app:
        app = app.replace("if(a==='back')", page_h + "if(a==='back')", 1)
        print("inserted page handler before back")
    else:
        raise SystemExit("cannot find insertion point")

# Also ensure other critical handlers exist
needed = {
    "sound": "if(a==='sound'){S.settings.sound=!S.settings.sound;save();render();return}",
    "settings": "if(a==='settings'){modal={type:'settings'};render();return}",
}
# check presence lightly
for k, stub in needed.items():
    if f"a==='{k}'" not in app:
        print("WARN missing handler", k)

app_path.write_text(app, encoding="utf-8")
r = subprocess.run(["node", "--check", str(app_path)], capture_output=True, text=True)
print("syntax", "OK" if r.returncode == 0 else r.stderr)
handlers2 = re.findall(
    r"a==='([^']+)'",
    app[app.find("addEventListener('click'") : app.find("addEventListener('click'") + 9000],
)
print("handlers now:", handlers2[:40])
print("has page", "page" in handlers2)
