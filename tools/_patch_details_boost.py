# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js")
app = p.read_text(encoding="utf-8")
needle = "<h3>Capacités</h3>"
insert = "${h.boostSummary?.length?`<p class=\"subtle\">Bonus équipement : ${h.boostSummary.map(esc).join(' · ')}</p>`:''}"
i = app.find(needle)
if i < 0:
    raise SystemExit("Capacités not found")
# only in details() — first occurrence after function details
d = app.find("function details")
i = app.find(needle, d)
if insert in app[d : d + 2000]:
    print("already patched")
else:
    app = app[:i] + insert + needle + app[i + len(needle) :]
    p.write_text(app, encoding="utf-8")
    print("patched")
