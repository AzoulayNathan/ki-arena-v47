# -*- coding: utf-8 -*-
from pathlib import Path
import re

app_path = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js")
app = app_path.read_text(encoding="utf-8")

# worlds() explorer/jouer
changes = 0

def repl_once(old, new, label):
    global app, changes
    if old in app:
        app = app.replace(old, new, 1)
        changes += 1
        print("ok", label)
        return True
    print("miss", label)
    return False

# Fix worlds detail button(s)
repl_once(
    "${button(icon('arrow')+' Explorer ce monde','page','data-page=\"modes\"','primary full')}",
    "${button('Jouer','page','data-page=\"modes\"','primary play-xl')}",
    "worlds explorer",
)
repl_once(
    "${button(icon('sword')+' Jouer','page','data-page=\"modes\"','primary')}",
    "${button('Jouer','page','data-page=\"modes\"','primary play-xl')}",
    "worlds sword jouer",
)

# setup commence
repl_once(
    "button('Commencer l’expédition','new-run','','primary full')",
    "button('Jouer','new-run','','primary play-xl')",
    "setup commence curly",
)
# try ascii apostrophe variants
for a in ["'", "'", "'", "’"]:
    old = f"button('Commencer l{a}expédition','new-run','','primary full')"
    if old in app:
        app = app.replace(old, "button('Jouer','new-run','','primary play-xl')", 1)
        changes += 1
        print("ok setup via", repr(a))
        break
else:
    m = re.search(r"button\('Commencer[^']*','new-run','','primary[^']*'\)", app)
    if m:
        app = app.replace(m.group(0), "button('Jouer','new-run','','primary play-xl')", 1)
        changes += 1
        print("ok setup regex", m.group(0)[:60])
    else:
        print("miss setup")

# Ensure modes play-xl already done; reinforce
if "primary play-xl')}</div>`}" not in app and "start-mode" in app:
    app2, n = re.subn(
        r"button\('Jouer','start-mode',`data-mode=\"\$\{m\[0\]\}\"`,'primary'\)",
        "button('Jouer','start-mode',`data-mode=\"${m[0]}\"`,'primary play-xl')",
        app,
        count=1,
    )
    app = app2
    changes += n
    print("modes reinforce", n)

app_path.write_text(app, encoding="utf-8")
print("total changes", changes)

# CSS play-xl
css_path = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v44\cards.css")
css = css_path.read_text(encoding="utf-8")
if ".play-xl" not in css and ".button.primary.play-xl" not in css:
    css += """

/* Explicit XL play CTA */
.button.primary.play-xl,
button.primary.play-xl{
  min-width:min(380px,92vw)!important;
  font-size:1.4rem!important;
  padding:18px 40px!important;
  margin-left:auto!important;
  margin-right:auto!important;
  display:inline-flex!important;
  justify-content:center!important;
  align-items:center!important;
}
"""
    css_path.write_text(css, encoding="utf-8")
    print("added play-xl css")
