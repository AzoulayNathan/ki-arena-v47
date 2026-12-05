# -*- coding: utf-8 -*-
"""Coherence round 2: CTAs, reveal centering, pack preview, mystery, scrap list, CSS."""
from pathlib import Path
import re, json, hashlib, subprocess

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
OUT.mkdir(parents=True, exist_ok=True)
app_p = V44 / "src/v40/app.js"
css_p = V44 / "src/v44/cards.css"
app = app_p.read_text(encoding="utf-8")
css = css_p.read_text(encoding="utf-8") if css_p.exists() else ""

changes = []

# ---- 1) modes: wrap Jouer/Reprendre in dual-cta ----
old_modes_btns = (
    '${button(\'Jouer\',\'start-mode\',`data-mode="${m[0]}"`,\'primary play-xl\')}'
    '${R()&&R().phase!==\'end\'&&m[0]===\'solo\'?button(\'Reprendre\',\'page\',\'data-page="run"\',\'primary play-xl play-alt\'):\'\'}'
)
# actual string in file after previous patch may vary
m = re.search(
    r"\$\{button\('Jouer','start-mode',`data-mode=\"\$\{m\[0\]\}\"`,'primary play-xl'\)\}"
    r"\$\{R\(\)&&R\(\)\.phase!=='end'&&m\[0\]==='solo'\?button\('Reprendre','page','data-page=\"run\"','primary play-xl play-alt'\):''\}",
    app,
)
if m:
    repl = (
        '<div class="actions dual-cta center">'
        "${button('Jouer','start-mode',`data-mode=\"${m[0]}\"`,'primary play-xl')}"
        "${R()&&R().phase!=='end'&&m[0]==='solo'?button('Reprendre','page','data-page=\"run\"','primary play-xl play-alt'):''}"
        "</div>"
    )
    app = app[: m.start()] + repl + app[m.end() :]
    changes.append("modes dual-cta wrap")
else:
    changes.append("modes dual-cta MISS")

# ---- 2) worlds: move CTAs already dual; ensure sticky order ----
# already has dual-cta center

# ---- 3) pick-reveal markup: ensure centered card shell ----
# find where reveal is rendered
m = re.search(r"reveal\s*\?\s*`|reveal&&|if\(reveal\)|pick-reveal", app)
print("reveal render search", m.group(0)[:40] if m else None, m.start() if m else None)
# broader
for pat in [r"pick-reveal", r"reveal-rays", r"MYSTÈRE RÉVÉLÉ", r"reveal\.label", r"reveal\.h"]:
    i = app.find(pat) if "'" not in pat else -1
    mm = re.search(pat, app)
    print(pat, mm.start() if mm else None)

m = re.search(r"\$\{reveal\?`[^`]{20,800}`:", app)
if not m:
    m = re.search(r"reveal\?`<[^`]+`:", app)
if m:
    (OUT / "_reveal_render.js").write_text(m.group(0), encoding="utf-8")
    print("reveal render ok", len(m.group(0)))
else:
    # try alternate template
    m = re.search(r".{0,30}pick-reveal.{0,500}", app)
    if m:
        (OUT / "_reveal_render.js").write_text(m.group(0), encoding="utf-8")
        print("reveal alt", len(m.group(0)))

# Fix reveal render if card not wrapped for centering
if "pick-reveal" in app:
    # Improve reveal overlay markup if using .card instead of shell
    old_rev = None
    m = re.search(
        r"`<div class=\"pick-reveal\"[^`]{0,900}`",
        app,
    )
    if m:
        old = m.group(0)
        (OUT / "_reveal_old.js").write_text(old, encoding="utf-8")
        # ensure structure uses v44-card-shell centered
        if "v44-card-shell" not in old and "reveal-card-wrap" not in old:
            new = old.replace(
                '<div class="pick-reveal">',
                '<div class="pick-reveal"><div class="reveal-card-wrap">',
                1,
            )
            # close wrap before closing pick-reveal content - tricky
            # Better rewrite fully
            changes.append("reveal markup needs rewrite")
        else:
            changes.append("reveal already wrapped")

# ---- 4) pack preview: show open pack when selected ----
old_pack = 'assets/worlds/${worldSlug(packWorld)}/pack-closed.webp" alt="Pack fermé"'
new_pack = 'assets/worlds/${worldSlug(packWorld)}/pack-open.webp" alt="Pack ${E.NAMES[packWorld]}"'
if old_pack in app:
    app = app.replace(old_pack, new_pack, 1)
    changes.append("pack preview open")
else:
    # try flexible
    m = re.search(r"big-pack\" src=\"assets/worlds/\$\{worldSlug\(packWorld\)\}/pack-[^\"]+\"", app)
    if m:
        app = app[: m.start()] + 'big-pack" src="assets/worlds/${worldSlug(packWorld)}/pack-open.webp"' + app[m.end() :]
        changes.append("pack preview open flex")
    else:
        changes.append("pack preview MISS")

# Also fix pack-choice hover to use open when selected via CSS/JS - change selected pack img
# In packs(): pack-choice uses pack-closed always. Use open for selected:
old_choice = 'src="assets/worlds/${worldSlug(w)}/pack-closed.webp"'
# need template with conditional - replace map body carefully
m = re.search(
    r"E\.WORLDS\.map\(w=>`<button class=\"pack-choice \$\{packWorld===w\?'selected':''\}\"[^`]+`\)",
    app,
)
if m:
    block = m.group(0)
    if "pack-open" not in block:
        block2 = block.replace(
            'src="assets/worlds/${worldSlug(w)}/pack-closed.webp"',
            'src="assets/worlds/${worldSlug(w)}/${packWorld===w?\'pack-open\':\'pack-closed\'}.webp"',
        )
        if block2 != block:
            app = app[: m.start()] + block2 + app[m.end() :]
            changes.append("pack choice open selected")
        else:
            changes.append("pack choice replace fail")
    else:
        changes.append("pack choice already open")
else:
    changes.append("pack choice map MISS")

# ---- 5) mystery: richer V14/V28 validated design ----
old_myst = (
    'if(hidden)return `<div class="v44-card-shell a-mystery v28-mystery ${cls}" data-face="v28-mystery" '
    'role="img" aria-label="Proposition mystère"><div class="v14-mystery-orbit" aria-hidden="true"><span>?</span></div>'
    "<small>UN DESTIN INCONNU</small><h2 class=\"mystery-title\">Le choix du mystère</h2>"
    "<p class=\"mystery-text\">Il attend ta décision pour se révéler.</p></div>`"
)
# find current
m = re.search(r"if\(hidden\)return `[^`]+`", app)
if m:
    (OUT / "_mystery_old.js").write_text(m.group(0), encoding="utf-8")
    new_myst = (
        'if(hidden)return `<div class="v44-card-shell a-mystery v28-mystery ${cls}" data-face="v28-mystery" '
        'role="img" aria-label="Proposition mystère">'
        '<div class="v28-mystery-bg" aria-hidden="true"></div>'
        '<div class="v14-mystery-orbit" aria-hidden="true"><i></i><i></i><i></i><span>?</span></div>'
        '<small class="mystery-kicker">DESTIN CACHÉ</small>'
        '<h2 class="mystery-title">Le choix du mystère</h2>'
        '<p class="mystery-text">Trois chemins. Un seul se révèle après ton choix.</p>'
        '<div class="mystery-seal" aria-hidden="true"><b>KI</b></div>'
        "</div>`"
    )
    app = app[: m.start()] + new_myst + app[m.end() :]
    changes.append("mystery markup restored")
else:
    changes.append("mystery markup MISS")

# ---- 6) CSS boosts: play-alt color, reveal center, mystery, sticky, draft art ----
css_extra = """

/* === V44 coherence round 2 === */
.button.primary.play-xl.play-alt,
button.primary.play-xl.play-alt{
  background: linear-gradient(135deg,#2a6f8f,#1a3d55)!important;
  border-color:#7ec8e8!important;
  color:#e8f6ff!important;
  box-shadow:0 8px 24px #0a304488, inset 0 1px 0 #ffffff33!important;
}
.button.primary.play-xl.play-alt:hover:not(:disabled){
  background: linear-gradient(135deg,#3589ad,#214d6a)!important;
  filter:brightness(1.06);
}
.button.primary.play-xl:not(.play-alt){
  background: linear-gradient(135deg,#c9a24a,#8a5a1e)!important;
  border-color:#f0d48a!important;
  color:#1a1208!important;
}
.dual-cta{
  display:flex!important;
  flex-wrap:wrap;
  gap:14px;
  align-items:center;
  justify-content:center;
}
.sticky-cta{
  position:sticky;
  top:12px;
  z-index:8;
  align-self:start;
}
.world-detail.sticky-cta,
.setup-panel.sticky-cta{
  max-height:calc(100vh - 24px);
  overflow:auto;
}
.world-detail .dual-cta,
.setup-panel .dual-cta,
.mode-focus .dual-cta{
  order:-1;
  margin-bottom:14px;
}
.pick-reveal{
  display:flex!important;
  flex-direction:column!important;
  align-items:center!important;
  justify-content:center!important;
}
.pick-reveal .reveal-card-wrap,
.pick-reveal > .v44-card-shell,
.pick-reveal > .v21-face,
.pick-reveal > .card{
  margin-left:auto!important;
  margin-right:auto!important;
  display:block!important;
}
.pick-reveal .v21-face,
.pick-reveal .v44-card-shell,
.pick-reveal .card{
  width:clamp(200px,26vw,320px)!important;
  max-width:90vw!important;
}
.pick-reveal .v21-art,
.pick-reveal .v21-face img,
.pick-reveal .card img{
  object-fit:cover!important;
  object-position:50% 18%!important;
  width:100%!important;
  height:100%!important;
}
/* mystery validated look */
.v28-mystery{
  position:relative;
  overflow:hidden;
  aspect-ratio:2/3;
  display:flex;
  flex-direction:column;
  align-items:center;
  justify-content:center;
  gap:10px;
  text-align:center;
  padding:18px 14px;
  border:4px solid #d4b56a;
  border-radius:16px;
  background:
    radial-gradient(circle at 50% 28%,#3a4d6288,transparent 50%),
    linear-gradient(165deg,#1c2836 0%,#0a1018 70%);
  color:#f2e6d0;
  box-shadow:0 0 0 2px #0a1827, 0 14px 28px #000a, inset 0 0 40px #0006;
}
.v28-mystery-bg{
  position:absolute;inset:0;pointer-events:none;
  background:
    repeating-linear-gradient(135deg,transparent 0 10px,#ffffff05 10px 11px),
    radial-gradient(circle at 50% 80%,#c9a24a22,transparent 55%);
}
.v14-mystery-orbit{
  position:relative;width:84px;height:84px;
  display:grid;place-items:center;
  border-radius:50%;
  border:2px dashed #e0c57a99;
  animation:mystery-spin 12s linear infinite;
}
.v14-mystery-orbit span{
  font:italic 900 42px/1 serif;color:#ffe7a8;
  text-shadow:0 0 18px #f0c35a99;
  animation:mystery-pulse 2.4s ease-in-out infinite;
}
.v14-mystery-orbit i{
  position:absolute;width:8px;height:8px;border-radius:50%;
  background:#f0d48a;box-shadow:0 0 10px #f0d48a;
}
.v14-mystery-orbit i:nth-child(1){top:-3px;left:50%;transform:translateX(-50%)}
.v14-mystery-orbit i:nth-child(2){bottom:8px;left:8px}
.v14-mystery-orbit i:nth-child(3){bottom:8px;right:8px}
.mystery-kicker{letter-spacing:.22em;font-size:9px;color:#d8c18a;z-index:1}
.mystery-title{font:italic 800 18px/1.2 serif;margin:0;z-index:1;color:#fff1c9}
.mystery-text{font-size:11px;line-height:1.35;opacity:.85;z-index:1;max-width:16ch}
.mystery-seal{
  position:absolute;bottom:12px;width:36px;height:36px;border-radius:50%;
  border:1px solid #d4b56a88;display:grid;place-items:center;
  background:#0c1420cc;font:italic 800 12px/1 serif;color:#e8d59a;
}
.mystery-emblem{
  font:italic 900 72px/1 serif;color:#ffe7a8;
  text-shadow:0 0 24px #f0c35a88;margin:12px 0;
}
@keyframes mystery-spin{to{transform:rotate(360deg)}}
@keyframes mystery-pulse{50%{transform:scale(1.08);opacity:.9}}
.design-gallery{margin-top:18px}
.atelier-grid{
  display:grid;
  grid-template-columns:repeat(auto-fill,minmax(160px,1fr));
  gap:16px;
  margin:12px 0 28px;
}
.design-tile{padding:10px;text-align:center;cursor:pointer}
.design-tile .eyebrow{display:block;margin-bottom:8px;font-size:9px}
.design-tile .v21-face,.design-tile .v44-card-shell{width:100%;max-width:180px;margin:0 auto}
.pack-choice.selected img{filter:drop-shadow(0 0 16px #e9b957aa) brightness(1.05)}
.big-pack{object-fit:contain!important;object-position:center!important}
/* uniform card art */
.v21-face .v21-art,
.v21-face img.v21-art,
.v44-card-shell img{
  object-fit:cover!important;
  object-position:50% 20%!important;
}
.draft-offers .v21-art,
.draft-offers img{
  object-fit:cover!important;
  object-position:50% 18%!important;
}
"""

# Remove duplicate old play-alt/mystery if we're appending - append once with marker
marker = "/* === V44 coherence round 2 === */"
if marker in css:
    # replace from marker to end-ish
    i = css.find(marker)
    css = css[:i] + css_extra
    changes.append("css round2 replaced")
else:
    css = css + "\n" + css_extra
    changes.append("css round2 appended")

# ---- 7) reveal render wrap ----
m = re.search(r"`<div class=\"pick-reveal\">.*?</div>`", app, re.S)
# templates are single-line often
m = re.search(r"reveal\?`<div class=\"pick-reveal\">[^`]+`:", app)
if m:
    old = m.group(0)
    (OUT / "_reveal_tpl.js").write_text(old, encoding="utf-8")
    if "reveal-card-wrap" not in old:
        # inject wrap around card(...)
        new = old.replace(
            '<div class="pick-reveal">',
            '<div class="pick-reveal"><div class="reveal-rays"></div><div class="reveal-card-wrap">',
            1,
        )
        # if reveal-rays already there, don't double
        if old.count("reveal-rays") >= 1:
            new = old.replace(
                '<div class="pick-reveal">',
                '<div class="pick-reveal"><div class="reveal-card-wrap">',
                1,
            )
            # close wrap before final elements - find card(...) end
            # Pattern typically: ...${card(...)}...<h2>...
            new2 = re.sub(
                r"(\$\{card\([^}]+\)\})",
                r"\1</div>",
                new,
                count=1,
            )
            if new2 != new:
                app = app[: m.start()] + new2 + app[m.end() :]
                changes.append("reveal wrap injected")
            else:
                changes.append("reveal wrap card pattern fail")
        else:
            app = app[: m.start()] + new + app[m.end() :]
            changes.append("reveal rays+wrap partial")
    else:
        changes.append("reveal already has wrap")
else:
    changes.append("reveal tpl MISS")

app_p.write_text(app, encoding="utf-8")
css_p.write_text(css, encoding="utf-8")

r = subprocess.run(["node", "--check", str(app_p)], capture_output=True, text=True)
print("syntax", r.returncode, (r.stderr or "OK")[:300])
(OUT / "_round2_changes.json").write_text(json.dumps(changes, indent=2, ensure_ascii=False), encoding="utf-8")
print("\n".join(changes))
