# -*- coding: utf-8 -*-
from pathlib import Path
import subprocess, re

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
app_p = V44 / "src/v40/app.js"
app = app_p.read_text(encoding="utf-8")

bad = "${icon(o.type==='heal'?'heart':o.type==='relic'?'star':'coin')<h2>"
good = "${icon(o.type==='heal'?'heart':o.type==='relic'?'star':'coin')}<h2>"
if bad in app:
    app = app.replace(bad, good, 1)
    print("fixed icon close")
else:
    print("bad pattern miss")
    j = app.find("o.type==='relic'?'star'")
    print(repr(app[j - 40 : j + 80]) if j >= 0 else "no")

# Fix pick-reveal wrap
j = app.find('class="pick-reveal"')
print("pick-reveal at", j)
(OUT / "_pick_reveal_now.js").write_text(app[j - 40 : j + 700], encoding="utf-8")

# Rewrite reveal overlay if needed
m = re.search(r"\$\{reveal\?`<div class=\"pick-reveal\">[^`]+`:", app)
if m:
    old = m.group(0)
    (OUT / "_reveal_tpl.js").write_text(old, encoding="utf-8")
    # Ensure centered wrap
    if "reveal-card-wrap" not in old:
        # Typical: ${reveal?`<div class="pick-reveal"><div class="reveal-rays"></div><span class="eyebrow">${reveal.label}</span>${card(reveal.h,{finish:reveal.finish,inspect:false})}<h2>${esc(reveal.h.name)}</h2>...
        new = old
        if "<div class=\"reveal-card-wrap\">" not in new:
            new = new.replace(
                "${card(reveal.h,{finish:reveal.finish,inspect:false})}",
                '<div class="reveal-card-wrap">${card(reveal.h,{finish:reveal.finish,inspect:false})}</div>',
                1,
            )
            if new != old:
                app = app[: m.start()] + new + app[m.end() :]
                print("reveal wrap ok")
            else:
                # try without inspect
                m2 = re.search(r"\$\{card\(reveal\.h,\{[^}]+\}\)\}", old)
                if m2:
                    wrapped = f'<div class="reveal-card-wrap">{m2.group(0)}</div>'
                    new = old[: m2.start()] + wrapped + old[m2.end() :]
                    app = app[: m.start()] + new + app[m.end() :]
                    print("reveal wrap via regex")
                else:
                    print("card(reveal) miss", old[:200])
    else:
        print("already wrapped")
else:
    print("reveal tpl still miss")
    # dump around reveal?
    for pat in ["reveal?", "reveal&&", "if(reveal)"]:
        k = app.find(pat)
        print(pat, k)

app_p.write_text(app, encoding="utf-8")
r = subprocess.run(["node", "--check", str(app_p)], capture_output=True, text=True)
print("syntax", r.returncode, (r.stderr or "OK")[:400])
