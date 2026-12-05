# -*- coding: utf-8 -*-
"""Fix inspect card size 0, restore V45 mystery, wire V50 combat/audio."""
from pathlib import Path
import re
import shutil

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
P = Path(r"C:\Users\User\Downloads\KI_ARENA_V50_PATCH_COMBAT_AUDIO_EXTRACT")
report = []

# ---------- 1) Copy V50 assets + modules ----------
for rel in [
    "assets/v50",
    "src/v50",
    "GALERIE_VFX_V50.html",
    "tests/v50.test.mjs",
    "scripts/generate-audio-v50.py",
    "data/REPORTS_V50",
]:
    src, dst = P / rel, G / rel
    if not src.exists():
        report.append(f"WARN missing patch path {rel}")
        continue
    if src.is_dir():
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    report.append(f"copied {rel}")

# ---------- 2) Minimal v49 stubs (patch imports these) ----------
v49 = G / "src/v49"
v49.mkdir(parents=True, exist_ok=True)
(v49 / "art-review.js").write_text(
    "export function rejectedPortrait(h){return false}\n", encoding="utf-8"
)
(v49 / "combat.js").write_text(
    "export function sound49(ctx,type){return false}\n", encoding="utf-8"
)
report.append("created src/v49 stubs")

# ---------- 3) Wire V50 into current app.js (surgical) ----------
app_path = G / "src/v40/app.js"
app = app_path.read_text(encoding="utf-8")
pat = (P / "src/v40/app.js").read_text(encoding="utf-8")

# Ensure V50 imports after cinema/map imports block
if "from '../v50/audio.js'" not in app:
    # insert after experience import
    anchor = "import {attackProfile,animate47,atmosphere,sound47,rankOf,packColors} from '../v47/experience.js';"
    inject = (
        "import {rejectedPortrait} from '../v49/art-review.js';\n"
        "import {sound49} from '../v49/combat.js';\n"
        "import {profile as profile50,delayFor as delay50} from '../v50/profiles.js';\n"
        "import {animate as animate50,atmosphere as atmosphere50,stateEffects as state50,cancelFX} from '../v50/visual.js';\n"
        "import {sfx as sfx50,soundtrack as soundtrack50,resumeAudio as resumeAudio50,stopSfx as stopSfx50} from '../v50/audio.js';\n"
        + anchor
    )
    if anchor not in app:
        raise SystemExit("experience import anchor missing")
    app = app.replace(anchor, inject, 1)
    report.append("added v50 imports")
else:
    report.append("v50 imports already present")

# Add fxDelay50 + sceneStamp50 state vars near other lets if missing
if "fxDelay50" not in app:
    # place after packAutoTimer or similar
    m = re.search(r"let packAutoTimer=null;", app)
    if m:
        app = app[: m.end()] + "let fxDelay50=760,sceneStamp50='';" + app[m.end() :]
        report.append("added fxDelay50 state")
    else:
        app = "let fxDelay50=760,sceneStamp50='';\n" + app
        report.append("prepended fxDelay50 state")

# Replace cue() with patch version that prefers sfx50 then falls back to existing
m = re.search(r"function cue\(type\)\{[\s\S]*?\n(?=function |\nconst |\nlet |\nasync )", app)
cue_pat = re.search(r"function cue\(type\)\{[\s\S]*?\n(?=function |\nconst |\nlet )", pat)
if m and cue_pat:
    # Keep current SFX_WAV fallback but prefer sfx50 first
    new_cue = (
        "function cue(type){if(!S.settings.sound)return;"
        "try{if(sfx50(type,{speed:type==='low'?1:S.settings.speed||1}))return;}catch{}"
        "try{if(sound49(audioContext(),type))return;}catch{}"
        "const wav=SFX_WAV[type];"
        "if(wav){const heavy=type==='ko'||type==='ultimate'||type==='boss'||type==='aura';"
        "if(playWav(wav,heavy?0.37:0.24)){try{sound47(audioContext(),type)}catch{}return}}"
        "try{if(sound47(audioContext(),type))return}catch{}"
        "const reduced=!S.settings.motion||matchMedia('(prefers-reduced-motion: reduce)').matches;"
        "const ambient=['menu','map','combat','boss','rest'].includes(type);"
        "if(ambient&&reduced)return;"
        "try{const ctx=audioContext();const o=ctx.createOscillator(),g=ctx.createGain();"
        "o.type=ambient?'sine':'square';o.frequency.value=ambient?110:320;"
        "g.gain.value=0.03;o.connect(g);g.connect(ctx.destination);"
        "o.start();g.gain.exponentialRampToValueAtTime(0.0001,ctx.currentTime+(ambient?0.4:0.08));"
        "o.stop(ctx.currentTime+(ambient?0.45:0.1));}catch{}}\n"
    )
    app = app[: m.start()] + new_cue + app[m.end() :]
    report.append("cue() prefers sfx50")
else:
    report.append("WARN cue() not replaced")

# Patch scheduleBattle / tickBattle delay from patch if present
if "fxDelay50" in app and "Math.max(130,fxDelay50)" not in app:
    app = app.replace(
        "timer=setTimeout(tickBattle,Math.max(100,560/S.settings.speed))",
        "timer=setTimeout(tickBattle,Math.max(130,fxDelay50))",
        1,
    )
    report.append("scheduleBattle uses fxDelay50")

# Inject animate50 into battle visual tick — find animate47 call in battle event handling
# Look for pattern used in patch
if "animate50(" not in app:
    # Find where animate47 is called with battle events
    # Common pattern in patch after profile resolution
    # Search current for animate47( in battle context
    battle_anim = list(re.finditer(r"animate47\([^;]+;", app))
    report.append(f"animate47 call sites: {len(battle_anim)}")
    # Insert after profile creation in tickBattle visual branch — extract from patch
    # Find in patch: animate50(e,actor,target,profile
    pm = re.search(
        r"if\(S\.settings\.sound\)\{sfx50\(profile\.family[\s\S]{0,400}?animate50\(e,actor,target,profile,\{speed,motion,extraTargets\}\);",
        pat,
    )
    # Find insertion point in current: after attackProfile / animate47
    cm = re.search(r"animate47\([^\)]*\);", app)
    if pm and cm:
        # Replace animate47 battle call block carefully — find larger context in current
        # Look for tickBattle visual handling chunk
        tb = re.search(
            r"(const profile=attackProfile\([\s\S]{0,500}?)(animate47\([^\)]*\);)",
            app,
        )
        if tb:
            # Prefer patch choreography: sfx50 + animate50, keep animate47 as fallback only if motion off
            replacement = (
                tb.group(1)
                + "const speed=S.settings.speed||1,motion=!!S.settings.motion;"
                + "if(S.settings.sound){sfx50(profile.family,{speed,seed:profile.seed});"
                + "if(profile.weapon&&profile.family!=='weapon')sfx50('weapon',{speed,seed:profile.seed})}"
                + "if(motion){animate50(e,actor,target,profile,{speed,motion,extraTargets});"
                + "fxDelay50=delay50(profile,speed);}else {animate47(e,actor,target,profile);}"
            )
            # Need extraTargets in scope — check
            app = app[: tb.start()] + replacement + app[tb.end() :]
            report.append("wired animate50/sfx50 into battle tick")
        else:
            # fallback: append helper note
            report.append("WARN could not find attackProfile+animate47 block")
    else:
        report.append("WARN animate50 injection skipped")

# atmosphere50 in battlefield markup if atmosphere( used
if "atmosphere50(" not in app and "${atmosphere(" in app:
    app = app.replace("${atmosphere(", "${atmosphere50(", 1)
    # might be more than one - replace all battlefield ones
    app = app.replace("${atmosphere(", "${atmosphere50(")
    report.append("atmosphere50 in battle markup")

# state50 on fighters if not present
if "state50(" not in app and "paintBattle" in app:
    # after fallen toggle, call state50(el,f)
    app = app.replace(
        'el.classList.toggle(\'fallen\',!f.alive);',
        'el.classList.toggle(\'fallen\',!f.alive);try{state50(el,f)}catch{}',
        1,
    )
    report.append("state50 in paintBattle")

# cancelFX on render / finishBattleUI
if "cancelFX()" not in app:
    app = app.replace(
        "function render(){clearTimeout(timer);",
        "function render(){clearTimeout(timer);try{cancelFX()}catch{};",
        1,
    )
    app = app.replace(
        "function finishBattleUI(){clearTimeout(timer);",
        "function finishBattleUI(){clearTimeout(timer);try{cancelFX();stopSfx50()}catch{};",
        1,
    )
    report.append("cancelFX on render/finish")

# soundtrack50 in sceneCue — patch music path
if "soundtrack50(" not in app:
    # Find musicNodes / sceneCue music start
    # Soft-wire: after scene determined, try soundtrack50
    m = re.search(r"function sceneCue\(force\)\{", app)
    if m:
        # after function start, we don't rewrite whole thing — wrap musicNodes push
        if "musicNodes" in app and "soundtrack50" not in app:
            # Replace music generator section lightly: when setting music, prefer soundtrack50
            # Look for typical: musicNodes.push
            if "musicNodes.push" in app:
                app = app.replace(
                    "musicNodes=[];",
                    "musicNodes=[];try{const st=soundtrack50(audioScene||'menu',R()?.act||0,{music:!!S.settings.music,ambience:!!S.settings.music||!!S.settings.sound});if(st)musicNodes.push(st)}catch{}",
                    1,
                )
                report.append("soundtrack50 hooked into musicNodes reset")
            else:
                report.append("WARN no musicNodes.push")
    # resumeAudio listeners
    if "resumeAudio50" not in app:
        app += "\ndocument.addEventListener('pointerdown',resumeAudio50,{capture:true});\ndocument.addEventListener('keydown',resumeAudio50,{capture:true});\n"
        report.append("resumeAudio50 listeners")

# ---------- 4) V45 mystery (classic v14) ----------
m = re.search(r"if\(hidden\)return `[\s\S]*?`;(?=const skin=)", app)
new_mystery = (
    "if(hidden)return `<div class=\"v44-card-shell a-mystery v14-mystery ${cls}\" data-face=\"v14-mystery\" "
    "role=\"img\" aria-label=\"Proposition mystère\">"
    "<div class=\"v14-mystery-orbit\"><span>?</span></div>"
    "<small>UN DESTIN INCONNU</small>"
    "<h2>Le choix du mystère</h2>"
    "<p>Il attend ta décision pour se révéler.</p>"
    "<strong>Choisir le mystère →</strong></div>`;"
)
if m:
    app = app[: m.start()] + new_mystery + app[m.end() :]
    report.append("mystery restored to V45 v14-mystery")
else:
    report.append("WARN mystery block missing")

# ---------- 5) Draft click opens inspect + selects ----------
app = app.replace(
    '<button class="card-hit" data-action="offer" data-index="${i}"',
    '<button class="card-hit" data-action="offer-inspect" data-index="${i}"',
    1,
)
# harden offer-inspect handler to also select
old_oi = (
    "if(a==='offer-inspect'){const o=R().offers[Number(el.dataset.index)];"
    "if(o.hidden){toast('Le mystère sera révélé après ton choix.');return}"
    "showInspect(o.id,o.finish);return}"
)
new_oi = (
    "if(a==='offer-inspect'){selected=Number(el.dataset.index);"
    "const o=R().offers[selected];if(!o)return;"
    "if(o.hidden){toast('Le mystère sera révélé après ton choix.');render();return}"
    "showInspect(o.id,o.finish);return}"
)
if old_oi in app:
    app = app.replace(old_oi, new_oi, 1)
    report.append("offer-inspect selects + opens inspect")
else:
    # looser replace
    m = re.search(r"if\(a==='offer-inspect'\)\{[\s\S]*?return\}", app)
    if m:
        app = app[: m.start()] + new_oi + app[m.end() :]
        report.append("offer-inspect handler replaced (loose)")
    else:
        report.append("WARN offer-inspect handler missing")

# Ensure collection cards use inspect:true (already default)
# Inventory/collection: ensure card() calls keep inspect default true

app_path.write_text(app, encoding="utf-8")
report.append("app.js written")

# ---------- 6) CSS: inspect / collection / reveal card sizing ----------
royal = G / "src/v48/royal.css"
css = royal.read_text(encoding="utf-8")
marker = "/* === inspect-visible-fix === */"
block = r"""
/* === inspect-visible-fix === */
.inspect-layout{
  display:grid!important;
  grid-template-columns:minmax(180px,280px) minmax(0,1fr)!important;
  gap:24px!important;
  align-items:start!important;
  width:100%!important;
}
.inspect-layout > div:first-child{
  width:100%!important;
  min-width:180px!important;
  max-width:280px!important;
  justify-self:center!important;
}
.inspect-layout .v44-card-shell,
.modal .v44-card-shell,
.pick-reveal .v44-card-shell,
.reveal-card-wrap .v44-card-shell,
.collection-layout .v44-card-shell,
.collection-grid .v44-card-shell,
.inventory-layout .v44-card-shell,
.end-team .v44-card-shell,
.roster .v44-card-shell{
  width:100%!important;
  max-width:280px!important;
  aspect-ratio:2/3!important;
  height:auto!important;
  min-height:200px!important;
  position:relative!important;
  display:block!important;
  container-type:inline-size!important;
}
.inspect-layout .cin47,
.modal .cin47,
.pick-reveal .cin47,
.reveal-card-wrap .cin47,
.collection-layout .cin47,
.inventory-layout .cin47{
  position:absolute!important;
  inset:0!important;
  width:100%!important;
  height:100%!important;
  display:block!important;
}
@media(max-width:720px){
  .inspect-layout{
    grid-template-columns:1fr!important;
  }
  .inspect-layout > div:first-child{
    max-width:240px!important;
    margin:0 auto!important;
  }
}

/* V45 mystery face */
.draft-offers .a-mystery.v14-mystery,
.v44-card-shell.v14-mystery{
  aspect-ratio:2/3!important;
  width:100%!important;
  min-height:0!important;
  margin:0!important;
  padding:14px 10px!important;
  border-radius:14px!important;
  background:radial-gradient(ellipse at 50% 35%,#1a3a4a,#0b1a24 75%)!important;
  border:3px solid #e7c986!important;
  box-shadow:0 1px 0 #f6e2ad,0 3px 0 #b8944a,0 6px 0 #6a4f22,0 10px 0 #2a1c0c,0 18px 34px #081822aa!important;
  color:#fff3ca!important;
  display:flex!important;
  flex-direction:column!important;
  align-items:center!important;
  justify-content:center!important;
  gap:8px!important;
  text-align:center!important;
}
.v14-mystery .v14-mystery-orbit{
  width:88px!important;height:88px!important;
  border-radius:50%!important;
  border:2px solid #9fd0ff66!important;
  box-shadow:0 0 28px #5eb0ff44!important;
  display:grid!important;place-items:center!important;
  margin:8px auto!important;
}
.v14-mystery .v14-mystery-orbit>span{
  font:700 52px/1 Georgia,serif!important;color:#f3d999!important;
  text-shadow:0 0 16px #e7c98688!important;
}
.v14-mystery small{font-size:9px!important;letter-spacing:1.5px!important;color:#e8cc91!important}
.v14-mystery h2{font:800 clamp(16px,3.2vw,22px)/1.1 Georgia,serif!important;color:#fff1c9!important;margin:0!important}
.v14-mystery p{font-size:11px!important;color:#cfe0ea!important;margin:0 6px!important;opacity:.9}
.v14-mystery strong{font-size:12px!important;color:#ffe7b0!important;border-bottom:1px solid #dfca9188;padding-bottom:2px}
"""
if marker in css:
    start = css.find(marker)
    # remove previous inspect-visible block until EOF-ish: keep content before marker
    css = css[:start].rstrip() + "\n" + block + "\n"
else:
    css = css.rstrip() + "\n" + block + "\n"
royal.write_text(css, encoding="utf-8")
report.append("royal.css inspect+mystery V45 styles")

# Also strengthen cards.css inspect rules
cards = G / "src/v44/cards.css"
cc = cards.read_text(encoding="utf-8")
if "inspect-layout > div:first-child" in cc or ".inspect-layout>div:first-child" in cc:
    cc = re.sub(
        r"\.inspect-layout>div:first-child\{[^}]*\}",
        ".inspect-layout>div:first-child{width:100%!important;min-width:180px!important;max-width:280px;margin:0 auto;}",
        cc,
        count=1,
    )
    cards.write_text(cc, encoding="utf-8")
    report.append("cards.css inspect first-child width fix")

# ---------- 7) index.html: link v50 combat.css + cache bust ----------
idx = G / "index.html"
html = idx.read_text(encoding="utf-8")
if "src/v50/combat.css" not in html:
    html = html.replace(
        'href="src/v48/royal.css',
        'href="src/v48/royal.css',
    )
    # insert after royal.css link
    html = re.sub(
        r'(<link rel="stylesheet" href="src/v48/royal\.css[^"]*">)',
        r'\1\n<link rel="stylesheet" href="src/v50/combat.css?v=v50a">',
        html,
        count=1,
    )
    report.append("index linked v50/combat.css")
html = re.sub(r"\?v=fiximg\d+", "?v=v50a", html)
html = html.replace("KI ARENA V47", "KI ARENA V50").replace("V47 —", "V50 —").replace("V47 ·", "V50 ·")
idx.write_text(html, encoding="utf-8")
report.append("index cache v50a")

print("\n".join(report))
print("DONE")
