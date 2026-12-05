# -*- coding: utf-8 -*-
from pathlib import Path
import re
import subprocess

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
eng_path = G / "src/v40/engine.js"
app_path = G / "src/v40/app.js"

eng = eng_path.read_text(encoding="utf-8")
# Fix double brace EVENTS
eng = eng.replace("export const EVENTS=[{{id:'market'", "export const EVENTS=[{id:'market'")
# Fix encoding mojibake if present - rewrite market event cleanly
eng = re.sub(
    r"\{id:'market',name:'[^']*',text:'[^']*',choices:\[[^\]]+\]\},",
    "{id:'market',name:'Le comptoir ambulant',text:'Un marchand de passage rachete tes cartes en trop — personnages ou equipements.',choices:[['browse','Ouvrir le comptoir','Vendre des cartes contre des zenis.'],['coins','Marchander un pourboire','Gagne 30 zenis.']]},",
    eng,
    count=1,
)
eng_path.write_text(eng, encoding="utf-8")

app = app_path.read_text(encoding="utf-8")
# Show around line 87
lines = app.splitlines()
for i in range(max(0, 70), min(len(lines), 110)):
    print(f"{i+1}:{lines[i][:160]}")

print("\n--- shop fn start ---")
m = re.search(r"function shop\(\)\{[\s\S]{0,500}", app)
print(m.group(0)[:500] if m else "no shop")
print("\n--- treasure ---")
m = re.search(r"function treasure\(\)\{[\s\S]{0,300}", app)
print(m.group(0)[:300] if m else "no treasure")

# Count braces balance in shop function
m = re.search(r"function shop\(\)\{", app)
if m:
    i = m.end() - 1
    depth = 0
    for j in range(i, min(len(app), i + 8000)):
        if app[j] == "{":
            depth += 1
        elif app[j] == "}":
            depth -= 1
            if depth == 0:
                print("shop ends at", j, "snippet end:", app[j - 40 : j + 40])
                break
    else:
        print("shop never closed, depth", depth)
