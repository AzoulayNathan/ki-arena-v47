# -*- coding: utf-8 -*-
"""Fix pack double-anim, blurred mystery, and portrait path fallbacks."""
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
app_path = G / "src/v40/app.js"
app = app_path.read_text(encoding="utf-8")
report = []

# ---------- 1) Pack open: always use selected world, no DB flash ----------
# Stage creation in open-packs
old_stage_img = 'stage.innerHTML=`<div class="pack47-halo"></div><img src="assets/worlds/db/pack-closed.webp?v=p4" alt="">'
new_stage_img = 'stage.innerHTML=`<div class="pack47-halo"></div><img src="assets/worlds/${worldSlug(packWorld)}/pack-closed.webp?v=p4" alt="" data-pack-anim="closed">'
if old_stage_img in app:
    app = app.replace(old_stage_img, new_stage_img, 1)
    report.append("open-packs stage starts with packWorld closed")
else:
    # try without ?v=p4
    old2 = 'stage.innerHTML=`<div class="pack47-halo"></div><img src="assets/worlds/db/pack-closed.webp" alt="">'
    if old2 in app:
        app = app.replace(old2, new_stage_img.replace("?v=p4", "?v=p4"), 1)
        report.append("open-packs stage fixed (no query)")
    else:
        report.append("WARN open-packs stage pattern not found")

# Ensure open switch only changes closed->open same world (already does worldSlug(packWorld))
# Harden: only swap if still closed, and mark open to avoid double swap races
old_swap = "stage.querySelector('img').src=`assets/worlds/${worldSlug(packWorld)}/pack-open.webp?v=p4`;cue('reveal'+rank)"
new_swap = "const img=stage.querySelector('img');if(img&&img.dataset.packAnim!=='open'){img.dataset.packAnim='open';img.src=`assets/worlds/${worldSlug(packWorld)}/pack-open.webp?v=p4`;cue('reveal'+rank)}"
if old_swap in app:
    app = app.replace(old_swap, new_swap, 1)
    report.append("pack swap guarded")
else:
    report.append("WARN pack swap not found")

# showPackAcquired hardcoded db
old_acq = 'stage.innerHTML=`<div class="pack47-halo"></div><span class="pack47-quality">BUTIN'
# find acquired img
acq = re.search(
    r"(function showPackAcquired\(w,count\)\{[^\}]*?stage\.innerHTML=`<div class=\"pack47-halo\"></div><span class=\"pack47-quality\">BUTIN[^`]*?<img src=\")([^\"]+)(\"[^`]*)",
    app,
)
if acq and "db/pack-closed" in acq.group(2):
    app = app[: acq.start(2)] + "assets/worlds/${worldSlug(w)}/pack-closed.webp?v=p4" + app[acq.end(2) :]
    report.append("showPackAcquired uses world pack")
else:
    # simpler replace first acquired occurrence
    marker = "aria-label='Booster obtenu'"
    i = app.find(marker)
    if i >= 0:
        chunk = app[i : i + 500]
        if "worlds/db/pack-closed" in chunk:
            app = app[:i] + chunk.replace(
                "assets/worlds/db/pack-closed.webp?v=p4",
                "assets/worlds/${worldSlug(w)}/pack-closed.webp?v=p4",
                1,
            ) + app[i + 500 :]
            report.append("showPackAcquired replaced in chunk")
        else:
            report.append(f"WARN acquired img: {chunk[chunk.find('img'):chunk.find('img')+80] if 'img' in chunk else 'none'}")
    else:
        report.append("WARN showPackAcquired marker missing")

# Prevent stacking two pack47-stage overlays
old_guard = "openingPacks=true;document.querySelectorAll('[data-action=\"open-packs\"]')"
if "document.querySelectorAll('.pack47-stage').forEach" not in app[app.find("a==='open-packs'") : app.find("a==='open-packs'") + 400]:
    app = app.replace(
        "openingPacks=true;document.querySelectorAll('[data-action=\"open-packs\"]')",
        "openingPacks=true;document.querySelectorAll('.pack47-stage').forEach(n=>n.remove());document.querySelectorAll('[data-action=\"open-packs\"]')",
        1,
    )
    report.append("clear prior pack47-stage before new open")

# ---------- 2) Mystery: blurred real card + v28 chrome ----------
old_mystery = (
    "if(hidden)return `<div class=\"v44-card-shell a-mystery v14-mystery ${cls}\" data-face=\"v14-mystery\" role=\"img\" "
    "aria-label=\"Proposition mystère\"><div class=\"v14-mystery-orbit\"><span>?</span></div><small>UN DESTIN INCONNU</small>"
    "<h2>Le choix du mystère</h2><p>Il attend ta décision pour se révéler.</p><strong>Choisir le mystère →</strong></div>`;"
)
# Note arrow may be special char
mystery_pat = re.compile(
    r"if\(hidden\)return `<div class=\"v44-card-shell a-mystery v1[48]-mystery \$\{cls\}\" data-face=\"v1[48]-mystery\"[^`]{50,800}`;",
    re.S,
)
m = mystery_pat.search(app)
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
if m:
    app = app[: m.start()] + new_mystery + app[m.end() :]
    report.append("mystery replaced with blurred v28 model")
else:
    # try looser
    i = app.find("if(hidden)return")
    j = app.find("`;const skin=", i)
    if i >= 0 and j > i:
        app = app[:i] + new_mystery + app[j + 1 :]  # keep from const skin - wait, new_mystery ends with `;
        # new_mystery already ends with `;
        # find after old mystery
        report.append("WARN used index splice - verifying")
    report.append(f"mystery regex match={bool(m)} i={i if 'i' in dir() else None}")

# Fix botched splice if needed - ensure `const skin=` still present once
if app.count("const skin=") != 1 and "const skin=[" in app:
    pass
report.append(f"const skin count={app.count('const skin=')}")

# ---------- 3) art(): stronger portrait resolution incl. v25 fallback ----------
old_art = "function art(h){if(!h)return '';if(h.category||h.params){const p=gearSvg({...h,category:h.category||'relique'});if(p&&!String(p).includes('missing-object'))return p;return h.portrait||p||'assets/v43/missing-object.webp'}return h.portrait||''}"
new_art = (
    "function art(h){if(!h)return '';"
    "if(h.category||h.params){const p=gearSvg({...h,category:h.category||'relique'});"
    "if(p&&!String(p).includes('missing-object'))return p;return h.portrait||p||'assets/v43/missing-object.webp'}"
    "if(h.portrait)return h.portrait;"
    "const uni=String(h.universe||(h.id||'').split(':')[0]||'');"
    "const slug={DB:'db',ONEPIECE:'onepiece',NARUTO:'naruto',HXH:'hxh',JOJO:'jojo',BERSERK:'berserk'}[uni];"
    "if(slug&&h.id){let local=String(h.id).split(':')[1]||'';"
    "for(const pref of [slug+'-',uni.toLowerCase()+'-']){if(local.startsWith(pref)){local=local.slice(pref.length);break}}"
    "const base=local.replace(/-(base|source)$/,'');"
    "return `assets/v25/portraits/${slug}/${local}.webp`}"
    "return ''}"
)
if old_art in app:
    app = app.replace(old_art, new_art, 1)
    report.append("art() v25 fallback added")
else:
    report.append("WARN art() pattern mismatch")

# ---------- 4) Engine: prefer PORTRAITS40 over recovered for heroes ----------
eng_path = G / "src/v40/engine.js"
eng = eng_path.read_text(encoding="utf-8")
old_por = "portrait:APPROVED_ART[h.id]?.path||RECOVERED_ART[h.id]?.path||PORTRAITS40[h.id]?.path||h.portrait"
new_por = "portrait:APPROVED_ART[h.id]?.path||PORTRAITS40[h.id]?.path||RECOVERED_ART[h.id]?.path||h.portrait"
old_st = "artStatus:APPROVED_ART[h.id]?.status||RECOVERED_ART[h.id]?.status||PORTRAITS40[h.id]?.status||h.portraitStatus"
new_st = "artStatus:APPROVED_ART[h.id]?.status||PORTRAITS40[h.id]?.status||RECOVERED_ART[h.id]?.status||h.portraitStatus"
if old_por in eng:
    eng = eng.replace(old_por, new_por, 1).replace(old_st, new_st, 1)
    eng_path.write_text(eng, encoding="utf-8")
    report.append("engine prefers PORTRAITS40 over recovered")
else:
    report.append("WARN engine portrait order already changed or missing")

app_path.write_text(app, encoding="utf-8")

# ---------- 5) CSS for blurred mystery ----------
css_path = G / "src/v44/cards.css"
css = css_path.read_text(encoding="utf-8")
marker = "/* === mystery blurred face === */"
block = r"""
/* === mystery blurred face === */
.a-mystery.mystery-blurred,
.v44-card-shell.mystery-blurred{
  position:relative!important;
  overflow:hidden!important;
  isolation:isolate;
}
.mystery-blur-host{
  position:absolute;inset:0;z-index:0;
  transform:scale(1.08);
  filter:blur(14px) saturate(.55) brightness(.42);
  opacity:.95;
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
.mystery-blur-host .cin47-fade{opacity:.35}
.mystery-blur-veil{
  position:absolute;inset:0;z-index:1;pointer-events:none;
  background:
    radial-gradient(ellipse at 50% 40%,#1a2438aa,transparent 60%),
    linear-gradient(180deg,#0a1228cc 0%,#0a122866 45%,#0a1228e6 100%);
  backdrop-filter:blur(2px);
}
.a-mystery.mystery-blurred .v28-mystery-bg{z-index:2}
.a-mystery.mystery-blurred .v14-mystery-orbit,
.a-mystery.mystery-blurred .mystery-kicker,
.a-mystery.mystery-blurred .mystery-title,
.a-mystery.mystery-blurred .mystery-text,
.a-mystery.mystery-blurred .mystery-seal{
  position:relative;z-index:3;
}
.a-mystery.mystery-blurred .mystery-title,
.a-mystery.mystery-blurred h2.mystery-title{
  color:#fff1c9!important;
  text-shadow:0 2px 10px #000c;
}
@media (prefers-reduced-motion:reduce){
  .mystery-blur-host{filter:blur(10px) brightness(.4)}
}
"""
if marker in css:
    css = re.sub(r"/\* === mystery blurred face === \*/[\s\S]*$", "", css).rstrip() + "\n" + block
else:
    css = css.rstrip() + "\n" + block
css_path.write_text(css, encoding="utf-8")
report.append("mystery blur CSS added")

# cache bust index
idx = G / "index.html"
html = idx.read_text(encoding="utf-8")
html2 = html.replace("?v=punch4", "?v=punch6").replace("?v=punch5", "?v=punch6").replace("?v=punch3", "?v=punch6")
if "?v=punch6" not in html2:
    html2 = re.sub(r"(\.css|\.js)(\?v=[^\"]*)?", r"\1?v=punch6", html2)
idx.write_text(html2, encoding="utf-8")
report.append("cache bust punch6")

# verify mystery + pack snippets
app = app_path.read_text(encoding="utf-8")
report.append("mystery-blurred in app: " + str("mystery-blurred" in app))
report.append("db pack-closed count: " + str(app.count("worlds/db/pack-closed")))
report.append("packWorld closed in stage: " + str("worldSlug(packWorld)}/pack-closed" in app))

(G / "reports/fix_pack_mystery_art.txt").write_text("\n".join(report), encoding="utf-8")
print("\n".join(report))
