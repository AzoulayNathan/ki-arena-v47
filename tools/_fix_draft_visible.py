# -*- coding: utf-8 -*-
"""Fix draft card visibility + restore classic locked mystery face."""
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
app_path = G / "src/v40/app.js"
app = app_path.read_text(encoding="utf-8")

# ---- Mystery: classic locked card (v20/v22), NOT text poster ----
mystery_re = re.compile(
    r"if\(hidden\)return `[^`]+`;",
    re.S,
)
new_mystery = (
    "if(hidden)return `<div class=\"v44-card-shell a-mystery v20-locked-mystery v22-mystery-face ${cls}\" "
    "data-face=\"v20-mystery\" role=\"img\" aria-label=\"Proposition mystère\">"
    "<span class=\"v16-offer-kind\">LE DESTIN GARDE SON SECRET</span>"
    "<div class=\"v14-mystery-orbit\" aria-hidden=\"true\"><span>?</span></div>"
    "<small>UN DESTIN INCONNU</small>"
    "<strong>Tenter le destin</strong>"
    "<em>Personnage</em>"
    "</div>`;"
)
m = mystery_re.search(app)
if not m or "if(hidden)return" not in m.group():
    # more precise: only the card() hidden branch
    i = app.find("function card(")
    j = app.find("if(hidden)return", i)
    k = app.find("`;const skin=", j)
    if j < 0 or k < 0:
        raise SystemExit("cannot find mystery branch")
    app = app[:j] + new_mystery + app[k + 1 :]  # keep from const skin - wait new ends with `;
    # new_mystery ends with `; so we need app from `const skin=`
    app = app_path.read_text(encoding="utf-8")
    j = app.find("if(hidden)return", app.find("function card("))
    k = app.find("const skin=", j)
    app = app[:j] + new_mystery + app[k:]
    print("mystery spliced via indices")
else:
    # replace only first hidden return inside card()
    i = app.find("function card(")
    m2 = mystery_re.search(app, i)
    if m2:
        app = app[: m2.start()] + new_mystery + app[m2.end() :]
        print("mystery regex replaced")
    else:
        raise SystemExit("mystery not found in card()")

app_path.write_text(app, encoding="utf-8")

# verify
app = app_path.read_text(encoding="utf-8")
assert "v20-locked-mystery" in app
assert "mystery-blurred" not in app[app.find("function card(") : app.find("function card(") + 1200]
print("mystery OK")

# ---- CSS fixes: draft layout + mystery look + bigger art ----
css_path = G / "src/v48/royal.css"
css = css_path.read_text(encoding="utf-8")
marker = "/* === draft-visible-fix === */"
block = r"""
/* === draft-visible-fix === */
.draft-layout{
  display:grid!important;
  grid-template-columns:1fr!important;
  gap:14px!important;
  align-items:stretch!important;
}
.draft-offers{
  display:grid!important;
  grid-template-columns:repeat(3,minmax(0,1fr))!important;
  gap:10px!important;
  width:100%!important;
  max-width:100%!important;
  order:0!important;
  align-items:stretch!important;
}
.draft-offers .offer{
  min-width:0!important;
  width:100%!important;
  padding:0!important;
  margin:0!important;
  background:transparent!important;
  border:0!important;
  box-shadow:none!important;
}
.draft-offers .card-hit{
  display:block!important;
  width:100%!important;
  padding:0!important;
  border:0!important;
  background:transparent!important;
}
.draft-offers .v44-card-shell,
.draft-offers .cin47,
.draft-offers .a-mystery{
  width:100%!important;
  max-width:none!important;
  aspect-ratio:2/3!important;
  height:auto!important;
  min-height:0!important;
}
.draft-offers .cin47{
  position:relative!important;
  inset:auto!important;
  display:block!important;
}
.draft-bottom{
  position:relative!important;
  top:auto!important;
  order:1!important;
  z-index:2!important;
  margin-top:8px!important;
  width:100%!important;
}
.draft-details,
.team-panel{
  order:2!important;
  width:100%!important;
}
@media(min-width:1100px){
  .draft-layout{
    grid-template-columns:220px minmax(0,1fr) 240px!important;
  }
  .team-panel{order:0!important;grid-column:1}
  .draft-offers{order:0!important;grid-column:2}
  .draft-details{order:0!important;grid-column:3}
  .draft-bottom{grid-column:1/-1;order:3!important}
}

/* Art window: dominate the face so portraits are obvious */
.cin47.royal48 .cin47-art,
.royal48 .cin47-art{
  top:8%!important;
  left:7%!important;
  right:7%!important;
  height:58%!important;
  z-index:1!important;
}
.cin47.royal48 .cin47-art img,
.royal48 .cin47-art img{
  width:100%!important;
  height:100%!important;
  object-fit:cover!important;
  object-position:50% 18%!important;
  display:block!important;
  opacity:1!important;
  visibility:visible!important;
}
.cin47-missing{display:none!important}
.cin47-art.art-error{background:#2a3348}
.cin47-art.art-error .cin47-missing{display:grid!important;place-items:center;height:100%;color:#c9d2e4;font-size:11px;text-align:center;padding:8px}

/* Classic locked mystery (ported, no .v19-app dependency) */
.v44-card-shell.v20-locked-mystery,
.a-mystery.v20-locked-mystery,
.v22-mystery-face{
  aspect-ratio:2/3!important;
  width:100%!important;
  min-height:0!important;
  margin:0!important;
  padding:14px 10px!important;
  border-radius:14px!important;
  background:radial-gradient(ellipse at 50% 35%,#284e56,#142c3b 75%)!important;
  border:3px solid #e7c986!important;
  box-shadow:0 1px 0 #f6e2ad,0 3px 0 #b8944a,0 6px 0 #6a4f22,0 10px 0 #2a1c0c,0 18px 34px #081822aa,inset 0 0 0 1px #fff3ca55!important;
  color:#fff3ca!important;
  display:flex!important;
  flex-direction:column!important;
  align-items:center!important;
  justify-content:space-between!important;
  gap:6px!important;
  text-align:center!important;
  overflow:visible!important;
  animation:v20-mystery-float 2.8s ease-in-out infinite;
}
.v20-locked-mystery .v16-offer-kind{
  display:block!important;
  font-size:8px!important;
  letter-spacing:.13em!important;
  color:#f1deb5!important;
  padding:0!important;
}
.v20-locked-mystery .v14-mystery-orbit{
  width:72px!important;
  height:92px!important;
  border-radius:14px!important;
  border:2px solid #f4dba3!important;
  background:linear-gradient(135deg,#d7ba7a44,transparent)!important;
  transform:rotate(-5deg)!important;
  box-shadow:10px 7px 0 -1px #50736355,10px 7px 0 0 #f4dba355,0 0 18px #e7c98655!important;
  display:grid!important;
  place-items:center!important;
  margin:4px auto!important;
  position:relative!important;
  animation:none!important;
}
.v20-locked-mystery .v14-mystery-orbit>span{
  font:700 52px/1 "Arena Display",Georgia,serif!important;
  color:#f3d999!important;
  transform:rotate(5deg)!important;
  text-shadow:0 0 16px #e7c98688!important;
}
.v20-locked-mystery small{
  font-size:8px!important;
  letter-spacing:1.6px!important;
  color:#e8cc91!important;
}
.v20-locked-mystery strong{
  font:800 clamp(14px,3.2vw,18px)/1.1 "Arena Display",Georgia,serif!important;
  color:#fff0c7!important;
  border-bottom:1px solid #dfca9188;
  padding-bottom:3px;
}
.v20-locked-mystery em{
  font-style:normal!important;
  font-size:11px!important;
  opacity:.85!important;
}
@keyframes v20-mystery-float{
  0%,100%{transform:translateY(0)}
  50%{transform:translateY(-5px)}
}
@media (prefers-reduced-motion:reduce){
  .v20-locked-mystery{animation:none!important}
}
"""

if marker in css:
    css = css.split(marker)[0].rstrip() + "\n" + block
else:
    css = css.rstrip() + "\n" + block
css_path.write_text(css, encoding="utf-8")
print("royal.css draft+mystery fixed")

# cache bust
idx = G / "index.html"
html = idx.read_text(encoding="utf-8")
html = re.sub(r"\?v=punch\d+", "?v=fiximg2", html)
html = re.sub(r"(\.css|\.js)(\?v=[^\"]*)?", lambda m: m.group(1) + "?v=fiximg2" if "manifest" not in m.group(0) else m.group(0), html)
# simpler
html = idx.read_text(encoding="utf-8")
for old in ["punch6", "punch5", "punch4", "punch3", "fiximg1"]:
    html = html.replace(f"?v={old}", "?v=fiximg2")
idx.write_text(html, encoding="utf-8")
print("cache", "fiximg2" in idx.read_text(encoding="utf-8"))
