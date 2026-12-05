# -*- coding: utf-8 -*-
from pathlib import Path
import re

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
app_p = V44 / "src/v40/app.js"
eng_p = V44 / "src/v40/engine.js"
app = app_p.read_text(encoding="utf-8")
eng = eng_p.read_text(encoding="utf-8")

old = "return [{type:'heal',amount:.35,token:uid()},...(relic?[{type:'relic',id:relic.id,token:uid()}]:[{type:'heal',amount:.55,token:uid()}])]}"
new = "return relic?[{type:'heal',amount:.35,token:uid()},{type:'relic',id:relic.id,token:uid()}]:[{type:'heal',amount:.45,token:uid()}]}"
if old in eng:
    eng = eng.replace(old, new, 1)
    print("eng relic ok")
else:
    # show current
    i = eng.find("kind==='relic'")
    print("current", eng[i : i + 280])

old_ui = "icon(o.type==='heal'?'heart':'coin')<h2>${o.type==='heal'?'Souffle partagé':'Provisions'}</h2><p>${o.type==='heal'?'Rend 35 % des PV max aux survivants.':'+'+o.amount+' zénis'}</p>"
new_ui = "icon(o.type==='heal'?'heart':o.type==='relic'?'star':'coin')<h2>${o.type==='heal'?'Souffle partagé':o.type==='relic'?'Relique':'Provisions'}</h2><p>${o.type==='heal'?'Rend ' + Math.round((o.amount||.35)*100) + ' % des PV max aux survivants.':o.type==='relic'?'Une relique pour la suite.':'Or déjà crédité.'}</p>"
# Careful: inside template literal, Math.round needs to be in ${}
new_ui = "icon(o.type==='heal'?'heart':o.type==='relic'?'star':'coin')<h2>${o.type==='heal'?'Souffle partagé':o.type==='relic'?'Relique':'Provisions'}</h2><p>${o.type==='heal'?`Rend ${Math.round((o.amount||.35)*100)} % des PV max aux survivants.`:o.type==='relic'?'Une relique pour la suite.':'Or déjà crédité.'}</p>"
if old_ui in app:
    app = app.replace(old_ui, new_ui, 1)
    print("reward ui ok")
else:
    print("reward ui miss")

# collection designs button after filter-reset small()
m = re.search(r"\$\{small\(icon\('refresh'\)\+'[^']*','filter-reset'\)\}", app)
if m:
    app = app.replace(m.group(0), m.group(0) + "${button('Designs','page','data-page=\"atelier\"','outline')}", 1)
    print("designs btn ok", m.group(0)[:60])
else:
    print("designs btn miss")

# modes focus: add Reprendre if run
old_modes = "${button('Jouer','start-mode',`data-mode=\"${m[0]}\"`,'primary play-xl')}</div>`}"
# find exact
m = re.search(r"\$\{button\('Jouer','start-mode',`data-mode=\"\$\{m\[0\]\}\"`,'primary play-xl'\)\}", app)
if m:
    repl = "${button('Jouer','start-mode',`data-mode=\"${m[0]}\"`,'primary play-xl')}${R()&&R().phase!=='end'&&m[0]==='solo'?button('Reprendre','page','data-page=\"run\"','primary play-xl play-alt'):''}"
    app = app[: m.start()] + repl + app[m.end() :]
    print("modes reprendre ok")
else:
    print("modes miss")

app_p.write_text(app, encoding="utf-8")
eng_p.write_text(eng, encoding="utf-8")

import subprocess
r = subprocess.run(["node", "--check", str(app_p)], capture_output=True, text=True)
print("syntax", r.returncode, r.stderr[:300] if r.stderr else "OK")
