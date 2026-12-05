# -*- coding: utf-8 -*-
from pathlib import Path
import re
import subprocess

p = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js")
app = p.read_text(encoding="utf-8")

# Show all declaration-like occurrences
for i, line in enumerate(app.splitlines(), 1):
    if re.search(r"\b(let|const|var)\b.*\bmusicNodes\b", line):
        print(f"DECL {i}: {line[:200]}")

# Keep the first declaration, remove later let musicNodes=...
# Pattern 1: appended to fxDelay50 line
app2 = app.replace("let fxDelay50=760,sceneStamp50='',musicNodes=[];", "let fxDelay50=760,sceneStamp50='';")
# Pattern 2: standalone prepended
app2 = app2.replace("let musicNodes=[];\nlet audio=null,musicNodes=[];", "let audio=null,musicNodes=[];")
app2 = app2.replace("let musicNodes=[];\n", "", 1) if app2.startswith("let musicNodes=[];\n") else app2

# If still duplicate: remove musicNodes from fxDelay if audio line also has it
decls = list(re.finditer(r"\blet\b[^\n]*\bmusicNodes\b", app2))
print("decl count after cleanup", len(decls))
if len(decls) > 1:
    # remove all but first
    # Simplest: change later `let audio=null,musicNodes=[]` to `let audio=null` if earlier exists
    first = decls[0].start()
    for d in reversed(decls[1:]):
        chunk = d.group(0)
        if "audio=null,musicNodes=[]" in chunk:
            app2 = app2[: d.start()] + chunk.replace(",musicNodes=[]", "") + app2[d.end() :]
        elif chunk.strip().startswith("let musicNodes"):
            # delete whole statement until semicolon
            end = app2.find(";", d.start()) + 1
            app2 = app2[: d.start()] + app2[end:]
        else:
            app2 = app2[: d.start()] + chunk.replace(",musicNodes=[]", "").replace("musicNodes=[];", "") + app2[d.end() :]

p.write_text(app2, encoding="utf-8")
r = subprocess.run(["node", "--check", str(p)], capture_output=True, text=True)
print("syntax", "OK" if r.returncode == 0 else r.stderr)
for i, line in enumerate(app2.splitlines(), 1):
    if re.search(r"\b(let|const|var)\b.*\bmusicNodes\b", line):
        print(f"FINAL {i}: {line[:200]}")
