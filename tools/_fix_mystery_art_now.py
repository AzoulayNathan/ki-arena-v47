# -*- coding: utf-8 -*-
"""Restore blurred mystery draft + permanent art stacking above fade."""
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")

# --- 1) Mystery: blurred real card ---
app_path = G / "src/v40/app.js"
app = app_path.read_text(encoding="utf-8")
m = re.search(r"if\(hidden\)return `[\s\S]*?`;(?=const skin=)", app)
if not m:
    raise SystemExit("mystery block not found")
new_mystery = (
    "if(hidden)return `<div class=\"v44-card-shell a-mystery v28-mystery mystery-blurred ${cls}\" data-face=\"v28-mystery\" "
    "role=\"img\" aria-label=\"Proposition mystère\">"
    "<div class=\"mystery-blur-host\" aria-hidden=\"true\">${cinemaCard(h,{finish:['black','white','gold'].includes(finish)?finish:'black',unit,art:art(h),effects:[],compact:true})}</div>"
    "<div class=\"mystery-blur-veil\" aria-hidden=\"true\"></div>"
    "<div class=\"v28-mystery-bg\" aria-hidden=\"true\"></div>"
    "<div class=\"v14-mystery-orbit\" aria-hidden=\"true\"><i></i><i></i><i></i><span>?</span></div>"
    "<small class=\"mystery-kicker\">DESTIN CACHÉ</small>"
    "<h2 class=\"mystery-title\">Le choix du mystère</h2>"
    "<p class=\"mystery-text\">Le visage reste brouillé jusqu’à ton choix.</p>"
    "<div class=\"mystery-seal\" aria-hidden=\"true\"><b>KI</b></div></div>`;"
)
app = app[: m.start()] + new_mystery + app[m.end() :]
app_path.write_text(app, encoding="utf-8")
print("mystery: blurred v28 ok", "mystery-blurred" in app)

# --- 2) royal.css art stack + blurred mystery styles ---
css_path = G / "src/v48/royal.css"
css = css_path.read_text(encoding="utf-8")
idx = css.find("/* Art window: dominate the face so portraits are obvious */")
if idx < 0:
    idx = css.find("/* === art-stack-fix === */")
if idx < 0:
    idx = len(css)
head = css[:idx].rstrip()
blur = r"""
/* === art-stack-fix === */
.cin47.royal48 .cin47-art,
.royal48 .cin47-art{
  top:8%!important;
  left:7%!important;
  right:7%!important;
  height:58%!important;
  z-index:3!important;
  overflow:hidden!important;
  background:#1a2030!important;
  max-height:none!important;
  border-radius:1.6%;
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
  filter:none!important;
  position:relative!important;
  z-index:1!important;
}
.cin47-missing{display:none!important}
.cin47-art.art-error{background:#2a3348}
.cin47-art.art-error .cin47-missing{display:grid!important;place-items:center;height:100%;color:#c9d2e4;font-size:11px;text-align:center;padding:8px}

.cin47.royal48 .cin47-fade,
.royal48 .cin47-fade,
.royal48.rank-1 .cin47-fade,
.royal48.rank-2 .cin47-fade,
.royal48.rank-6 .cin47-fade,
.royal48.rank-7 .cin47-fade{
  z-index:2!important;
  background:linear-gradient(to bottom,transparent 72%,rgba(var(--panel-rgb),.35) 84%,rgba(var(--panel-rgb),.92) 100%)!important;
  pointer-events:none!important;
}
.cin47.royal48 .royal48-frame,
.royal48-frame{
  z-index:4!important;
  background:transparent!important;
}

/* Blurred mystery face (real card under blur) */
.a-mystery.mystery-blurred,
.v44-card-shell.mystery-blurred{
  position:relative!important;
  overflow:hidden!important;
  isolation:isolate;
  aspect-ratio:2/3!important;
  width:100%!important;
  min-height:0!important;
  margin:0!important;
  padding:0!important;
  border-radius:14px!important;
  border:2px solid #e7c986!important;
  box-shadow:0 10px 28px #081822aa!important;
  background:#0a1228!important;
  color:#fff3ca!important;
  display:flex!important;
  flex-direction:column!important;
  align-items:center!important;
  justify-content:flex-end!important;
  gap:4px!important;
  text-align:center!important;
}
.mystery-blur-host{
  position:absolute;inset:-2%;z-index:0;
  transform:scale(1.1);
  filter:blur(12px) saturate(.55) brightness(.45);
  opacity:1;
  pointer-events:none;
}
.mystery-blur-host .cin47,
.mystery-blur-host .royal48{
  width:100%!important;height:100%!important;
}
.mystery-blur-host .cin47-name,
.mystery-blur-host .cin47-stats,
.mystery-blur-host .cin47-effect,
.mystery-blur-host .royal48-frame,
.mystery-blur-host .cin47-fade{opacity:.4}
.mystery-blur-veil{
  position:absolute;inset:0;z-index:1;pointer-events:none;
  background:
    radial-gradient(ellipse at 50% 38%,#1a243866,transparent 55%),
    linear-gradient(180deg,#0a122899 0%,#0a122833 40%,#0a1228e8 100%);
}
.a-mystery.mystery-blurred .v28-mystery-bg{
  position:absolute;inset:0;z-index:2;pointer-events:none;
  background:radial-gradient(circle at 50% 30%,#e7c98622,transparent 55%);
}
.a-mystery.mystery-blurred .v14-mystery-orbit,
.a-mystery.mystery-blurred .mystery-kicker,
.a-mystery.mystery-blurred .mystery-title,
.a-mystery.mystery-blurred .mystery-text,
.a-mystery.mystery-blurred .mystery-seal{
  position:relative;z-index:3;
}
.a-mystery.mystery-blurred .v14-mystery-orbit{
  width:70px;height:88px;margin:0 auto 6px;
  border-radius:12px;border:2px solid #f4dba3;
  display:grid;place-items:center;
  background:linear-gradient(135deg,#d7ba7a33,transparent);
  box-shadow:0 0 18px #e7c98655;
  transform:rotate(-4deg);
}
.a-mystery.mystery-blurred .v14-mystery-orbit>span{
  font:700 48px/1 Georgia,serif;color:#f3d999;transform:rotate(4deg);
  text-shadow:0 0 14px #e7c98688;
}
.a-mystery.mystery-blurred .mystery-kicker{
  font-size:8px;letter-spacing:.14em;color:#f1deb5;margin-top:auto;
}
.a-mystery.mystery-blurred .mystery-title{
  color:#fff1c9!important;font:800 clamp(14px,3vw,20px)/1.1 Georgia,serif!important;
  text-shadow:0 2px 10px #000c;margin:0 8px 2px!important;
}
.a-mystery.mystery-blurred .mystery-text{
  color:#d9c89a;font-size:10px;margin:0 10px 10px;opacity:.9;
}
.a-mystery.mystery-blurred .mystery-seal{
  position:absolute;top:10px;right:10px;z-index:4;
  width:28px;height:28px;border-radius:50%;
  border:1px solid #e7c986;display:grid;place-items:center;
  background:#142033cc;font:800 9px Georgia,serif;color:#f4e0a8;
}
@media (prefers-reduced-motion:reduce){
  .mystery-blur-host{filter:blur(10px) brightness(.4)}
}
"""
css_path.write_text(head + "\n" + blur + "\n", encoding="utf-8")
print("royal.css art-stack + blurred mystery styles ok")

# --- 3) cache bust ---
idx_html = G / "index.html"
html = idx_html.read_text(encoding="utf-8")
html2 = html.replace("fiximg2", "fiximg3").replace("fiximg1", "fiximg3")
if html2 == html:
    html2 = re.sub(r"(\.(?:css|js))\?v=[^\"']+", r"\1?v=fiximg3", html)
idx_html.write_text(html2, encoding="utf-8")
print("index cache", "fiximg3" in html2)
print("DONE")
