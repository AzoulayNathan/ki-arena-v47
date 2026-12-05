# -*- coding: utf-8 -*-
from pathlib import Path
import re
import subprocess

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
eng_path = G / "src/v40/engine.js"
app_path = G / "src/v40/app.js"

eng = eng_path.read_text(encoding="utf-8")
# Fix missing brace before spring after market
eng = eng.replace(
    "['coins','Marchander un pourboire','Gagne 30 zénis.']]},id:'spring'",
    "['coins','Marchander un pourboire','Gagne 30 zenis.']]},{id:'spring'",
)
# Also ascii variant
eng = eng.replace(
    "['coins','Marchander un pourboire','Gagne 30 zenis.']]},id:'spring'",
    "['coins','Marchander un pourboire','Gagne 30 zenis.']]},{id:'spring'",
)
# Broader fix: }},id:'spring' → }},{id:'spring'
eng = re.sub(r"\}\],\},id:'spring'", "]]},{id:'spring'", eng)
eng = re.sub(r"\]\],\},id:'spring'", "]]},{id:'spring'", eng)
eng = re.sub(r"\}\],id:'spring'", "}],{id:'spring'", eng)
# The actual broken pattern from error: ']]},id:'spring'
if "]]},id:'spring'" in eng:
    eng = eng.replace("]]},id:'spring'", "]]},{id:'spring'", 1)
    print("fixed ]],},id spring")
if "]}},id:'spring'" in eng:
    eng = eng.replace("]}},id:'spring'", "}}},{id:'spring'", 1)
# Show EVENTS start
i = eng.find("export const EVENTS=")
print(eng[i : i + 350])
eng_path.write_text(eng, encoding="utf-8")

app = app_path.read_text(encoding="utf-8")
# Remove extra } after shop function: pattern `}\n}\nconst EVENT_ART
app2 = app.replace(
    "${button('Continuer la route','leave','','primary')}</div>`}\n}\nconst EVENT_ART",
    "${button('Continuer la route','leave','','primary')}</div>`}\nconst EVENT_ART",
    1,
)
if app2 == app:
    # try more generic: after shop closing template, drop duplicate brace before EVENT_ART
    app2 = re.sub(
        r"(Continuer la route','leave','','primary')\}\</div>`\}\n\}\nconst EVENT_ART",
        r"\1}</div>`}\nconst EVENT_ART",
        app,
        count=1,
    )
if app2 == app:
    # line-based: if line after shop template close is lone }, remove it when next is EVENT_ART
    lines = app.splitlines(True)
    out = []
    for i, line in enumerate(lines):
        if (
            line.strip() == "}"
            and i > 0
            and "Continuer la route" in lines[i - 1]
            and i + 1 < len(lines)
            and "EVENT_ART" in lines[i + 1]
        ):
            # previous line already closed function with `}
            if lines[i - 1].rstrip().endswith("`}"):
                print("removing extra brace line", i + 1)
                continue
        out.append(line)
    app2 = "".join(out)

app_path.write_text(app2, encoding="utf-8")

for p in [eng_path, app_path]:
    r = subprocess.run(["node", "--check", str(p)], capture_output=True, text=True)
    print(p.name, "OK" if r.returncode == 0 else r.stderr[:400])
