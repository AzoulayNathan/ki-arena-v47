# -*- coding: utf-8 -*-
from pathlib import Path
import re, subprocess

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
app_p = V44 / "src/v40/app.js"
app = app_p.read_text(encoding="utf-8")

j = app.find("reveal?")
(OUT / "_reveal_q.js").write_text(app[j : j + 800], encoding="utf-8")
print("reveal? snippet written")

j = app.find('class="pick-reveal"')
(OUT / "_pick_reveal_now.js").write_text(app[max(0, j - 120) : j + 900], encoding="utf-8")

# find function that builds overlay
m = re.search(r"function (overlay|modals|chrome|shell|paint|render)\(", app)
print("fns", [(x.group(1), x.start()) for x in re.finditer(r"function (\w+)\(", app) if "reveal" in app[x.start():x.start()+200] or x.group(1) in ("overlay","modals","chrome","ui","view","page") ][:20])

# Search for pick-reveal construction
m = re.search(r"pick-reveal[^`]{0,20}", app)
# Get the template literal containing pick-reveal
# Find backtick start before pick-reveal
k = app.find("pick-reveal")
bt = app.rfind("`", 0, k)
bt2 = app.find("`", k)
snip = app[bt : bt2 + 1]
(OUT / "_pick_reveal_tpl.js").write_text(snip, encoding="utf-8")
print("tpl len", len(snip), "starts", snip[:80])

# Inject wrap
if "reveal-card-wrap" not in snip:
    new = snip
    m2 = re.search(r"\$\{card\(reveal\.h,\{[^}]+\}\)\}", snip)
    if m2:
        wrapped = '<div class="reveal-card-wrap">' + m2.group(0) + "</div>"
        new = snip[: m2.start()] + wrapped + snip[m2.end() :]
        app = app[:bt] + new + app[bt2 + 1 :]
        print("wrapped ok")
    else:
        print("no card(reveal.h) in tpl")
        print(snip[:400])
else:
    print("already has wrap")

app_p.write_text(app, encoding="utf-8")
r = subprocess.run(["node", "--check", str(app_p)], capture_output=True, text=True)
print("syntax", r.returncode, (r.stderr or "OK")[:200])
