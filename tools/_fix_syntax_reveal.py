# -*- coding: utf-8 -*-
from pathlib import Path
import re, subprocess

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
app_p = V44 / "src/v40/app.js"
app = app_p.read_text(encoding="utf-8")

# Extract around rewards function for broken template
i = app.find("function rewards")
(OUT / "_rewards_broken.js").write_text(app[i : i + 2200], encoding="utf-8")

# Find the boon-art section - nested backticks likely broke
# simpler: find Souffle / Rend
j = app.find("Souffle partagé")
(OUT / "_around_souffle.js").write_text(app[j - 200 : j + 500] if j >= 0 else "MISS", encoding="utf-8")

# Fix: replace nested template with string concat safe version
# Bad pattern uses nested ` inside outer `
# Look for: o.type==='heal'?`Rend
bad = None
m = re.search(r"o\.type==='heal'\?`Rend[^`]+`", app)
if m:
    print("nested backtick found", m.group(0)[:120])
    # Replace with + concat that works inside outer template
    # Inside outer `...`, we need ${o.type==='heal'?('Rend '+Math.round(...)+' %...'):(...)}
    old = m.group(0)
    # The full p tag content
    m2 = re.search(
        r"<p>\$\{o\.type==='heal'\?`Rend \$\{Math\.round\(\(o\.amount\|\|\.35\)\*100\)\} % des PV max aux survivants\.`:o\.type==='relic'\?'Une relique pour la suite\.':'Or déjà crédité\.'\}</p>",
        app,
    )
    if m2:
        new_p = (
            "<p>${o.type==='heal'?('Rend '+Math.round((o.amount||.35)*100)+' % des PV max aux survivants.')"
            ":o.type==='relic'?'Une relique pour la suite.':'Or déjà crédité.'}</p>"
        )
        app = app[: m2.start()] + new_p + app[m2.end() :]
        print("fixed nested template")
    else:
        print("full p pattern miss")
        (OUT / "_nested_fail.txt").write_text(app[m.start() - 80 : m.start() + 350], encoding="utf-8")
else:
    print("no nested Rend backtick - check other")
    # maybe the break is elsewhere - mystery markup?
    # node --check pointed at rewards line

# Also check mystery - restored OK
j = app.find("if(hidden)return")
(OUT / "_mystery_now.js").write_text(app[j : j + 600] if j >= 0 else "MISS", encoding="utf-8")

# Fix pick-reveal render
j = app.find("pick-reveal")
(OUT / "_pick_reveal_now.js").write_text(app[j - 80 : j + 500], encoding="utf-8")

app_p.write_text(app, encoding="utf-8")
r = subprocess.run(["node", "--check", str(app_p)], capture_output=True, text=True)
print("syntax", r.returncode)
if r.stderr:
    (OUT / "_syntax_err.txt").write_text(r.stderr, encoding="utf-8")
    print(r.stderr[:500])
