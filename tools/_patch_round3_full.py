# -*- coding: utf-8 -*-
"""Round 3: blur, SP+10, heal 25%, packs UX, scroll center, mystery V14, combat FX, events."""
from pathlib import Path
import re, shutil, subprocess, hashlib

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
OUT.mkdir(parents=True, exist_ok=True)

app_p = V44 / "src/v40/app.js"
eng_p = V44 / "src/v40/engine.js"
cards_p = V44 / "src/v21/cards.js"
css_cards = V44 / "src/v44/cards.css"
css_face = V44 / "src/v44/v30-face-bundle.css"
css_game = V44 / "src/v40/game.css"

app = app_p.read_text(encoding="utf-8")
eng = eng_p.read_text(encoding="utf-8")
cards = cards_p.read_text(encoding="utf-8")
face_css = css_face.read_text(encoding="utf-8") if css_face.exists() else ""
cards_css = css_cards.read_text(encoding="utf-8") if css_cards.exists() else ""
game_css = css_game.read_text(encoding="utf-8")

changes = []

# ========== 1) Remove SP +10% mark ==========
old_sp = "+(special?'<b class=\"v22-special-mark\" title=\"Édition spéciale : statistiques / intensité numérique +10 %\">SP +10 %</b>':'')"
# actual uses different quote style from extract
old_sp2 = "+(special?'<b class=\"v22-special-mark\" title=\"Édition spéciale : statistiques / intensité numérique +10 %\">SP +10 %</b>':'')"
# from file:
m = re.search(r"\+\(special\?'<b class=\"v22-special-mark\"[^']*'<\/b>':''\)", cards)
if not m:
    m = re.search(r"\+\(special\?'<b class=\\\"v22-special-mark\\\"[^']*'<\/b>':''\)", cards)
if not m:
    # raw from extract
    m = re.search(r"\+\(special\?'<b class=\"v22-special-mark\"[^>]*>SP \+10 %</b>':''\)", cards)
if m:
    cards = cards[: m.start()] + "+(special?'': '')" + cards[m.end() :]
    # cleaner: just empty
    cards = cards.replace("+(special?'': '')", "+''", 1)
    changes.append("removed SP+10 mark")
else:
    # try simpler
    if "SP +10 %" in cards:
        cards = re.sub(
            r"\+\(special\?'<b class=\"v22-special-mark\"[^>]*>SP \+10 %</b>':''\)",
            "+''",
            cards,
            count=1,
        )
        changes.append("removed SP+10 via sub")
    else:
        changes.append("SP+10 already gone?")

# Also hide via CSS as safety
# ========== 2) Heal 25% ==========
eng2 = eng.replace("amount:.35", "amount:.25")
# fallback heal 45 -> 30
eng2 = eng2.replace("amount:.45", "amount:.30")
# event heal text .35 -> keep engine heal(r,.35) also to .25
eng2 = eng2.replace("heal(r,.35)", "heal(r,.25)")
eng2 = eng2.replace("Rend 35 %", "Rend 25 %")
if eng2 != eng:
    eng = eng2
    changes.append("heal 25%")
# app UI text for heal
app = app.replace("35 % des PV", "25 % des PV")
app = app.replace("35% des PV", "25% des PV")
app = re.sub(r"\(o\.amount\|\|\.35\)", "(o.amount||.25)", app)

# ========== 3) Mystery = old V14 design ==========
m = re.search(r"if\(hidden\)return `[^`]+`", app)
if m:
    new_myst = (
        'if(hidden)return `<div class="v44-card-shell a-mystery v14-mystery ${cls}" data-face="v14-mystery" '
        'role="img" aria-label="Proposition mystère">'
        '<div class="v14-mystery-orbit"><span>?</span></div>'
        "<small>UN DESTIN INCONNU</small>"
        "<h2>Le choix du mystère</h2>"
        "<p>Il attend ta décision pour se révéler.</p>"
        "<strong>Choisir le mystère →</strong>"
        "</div>`"
    )
    app = app[: m.start()] + new_myst + app[m.end() :]
    changes.append("mystery V14 restored")

# ========== 4) Settings: packAutoReveal ==========
old_set = "settings:{name:'Azoulay',sound:true,music:false,motion:true,creator:true,speed:1,seeded:false,seed:'KI-ARENA',difficulty:'adventure'}"
new_set = "settings:{name:'Azoulay',sound:true,music:false,motion:true,creator:true,speed:1,seeded:false,seed:'KI-ARENA',difficulty:'adventure',packAutoReveal:true}"
if old_set in app:
    app = app.replace(old_set, new_set, 1)
    changes.append("packAutoReveal setting")
elif "packAutoReveal" not in app:
    app = app.replace("difficulty:'adventure'}", "difficulty:'adventure',packAutoReveal:true}", 1)
    changes.append("packAutoReveal setting flex")

# settings checkbox in modal
old_chk = '<label class="check"><input type="checkbox" id="settings-motion" ${S.settings.motion?\'checked\':\'\'}>Animations et effets lumineux</label>'
# actual escaping in file:
if 'id="settings-motion"' in app and "packAutoReveal" not in app[app.find('id="settings-motion"') : app.find('id="settings-motion"') + 400]:
    app = app.replace(
        'id="settings-motion" ${S.settings.motion?\'checked\':\'\'}>Animations et effets lumineux</label>',
        'id="settings-motion" ${S.settings.motion?\'checked\':\'\'}>Animations et effets lumineux</label>'
        '<label class="check"><input type="checkbox" id="settings-pack-auto" ${S.settings.packAutoReveal!==false?\'checked\':\'\'}>Révéler les packs automatiquement (1 carte / 2 s)</label>',
        1,
    )
    changes.append("settings checkbox pack auto")

# settings change handler - find settings-motion listener
if "settings-pack-auto" not in app or "packAutoReveal" not in app[app.find("settings-motion") : app.find("settings-motion") + 800] if "settings-motion" in app else True:
    # find where settings-motion is read
    m = re.search(r"settings-motion['\"]?\)|getElementById\(['\"]settings-motion", app)
    print("motion handler", m.start() if m else None)
    # look for change handlers pattern
    m = re.search(r"settings-motion.*?checked", app)
    if m:
        (OUT / "_r3_motion_bind.txt").write_text(app[m.start() - 100 : m.start() + 500], encoding="utf-8")

# ========== 5) Worlds/modes scroll to detail + center ==========
old_world = "a==='world'){S.world=el.dataset.world;S.worlds=[S.world];packWorld=S.world;save();render();return}"
new_world = (
    "a==='world'){S.world=el.dataset.world;S.worlds=[S.world];packWorld=S.world;save();render();"
    "requestAnimationFrame(()=>{const t=document.querySelector('.world-detail,.setup-panel,.mode-focus');"
    "t?.scrollIntoView({behavior:'smooth',block:'center'});});return}"
)
if old_world in app:
    app = app.replace(old_world, new_world, 1)
    changes.append("world scroll center")
else:
    changes.append("world handler miss")

old_mode = "a==='mode-preview'){S.mode=el.dataset.mode;if(S.page==='home')navigate('modes');else{save();render()}return}"
new_mode = (
    "a==='mode-preview'){S.mode=el.dataset.mode;if(S.page==='home')navigate('modes');else{save();render()}"
    "requestAnimationFrame(()=>{const t=document.querySelector('.mode-focus');"
    "t?.scrollIntoView({behavior:'smooth',block:'center'});});return}"
)
if old_mode in app:
    app = app.replace(old_mode, new_mode, 1)
    changes.append("mode scroll center")

# ========== 6) Home pack shiny ==========
app = app.replace(
    'class="home-pack"',
    'class="home-pack home-pack-shiny"',
    1,
)

# ========== 7) Packs UI: bigger preview, auto-reveal checkbox, opening FX ==========
# Replace packs() function core - find and enhance
# Add checkbox near pack actions
old_actions = '${button(\'Ouvrir 1 pack\',\'open-packs\',\'data-count="1" \'+(!available.length?\'disabled\':\'\'),\'primary\')}'
# flexible
m = re.search(
    r"\$\{button\('Ouvrir 1 pack','open-packs','data-count=\"1\" '\+\(!available\.length\?'disabled':''\),'primary'\)\}",
    app,
)
if m:
    insert = (
        '<label class="check pack-auto-check"><input type="checkbox" id="pack-auto-reveal" '
        "${S.settings.packAutoReveal!==false?'checked':''}>Auto-révélation (2 s)</label>"
        + m.group(0)
    )
    app = app[: m.start()] + insert + app[m.end() :]
    changes.append("pack auto checkbox in packs()")

# Enhance open-packs with dissect + flash + schedule auto reveal
old_open = None
m = re.search(r"if\(a==='open-packs'\)\{.*?return\}", app, re.S)
if m:
    old_open = m.group(0)
    new_open = r"""if(a==='open-packs'){if(openingPacks)return;const ps=pendingPacks().filter(p=>p.worlds.includes(packWorld)).slice(0,Number(el.dataset.count));if(!ps.length)return;packCards=ps.flatMap(p=>openPack(p.id).cards);S.opened+=ps.length;revealed=new Set();save();openingPacks=true;document.querySelectorAll('[data-action="open-packs"]').forEach(b=>b.disabled=true);const spot=$('.pack-spot')||$('.pack-choice.selected');const packImage=$('.pack-spot .big-pack')||$('.pack-choice.selected img');const flash=document.createElement('div');flash.className='pack-flash';document.body.append(flash);if(S.settings.motion&&packImage){packImage.classList.add('pack-dissect');packImage.animate([{transform:'rotate(0) scale(1)',filter:'brightness(1)'},{transform:'rotate(-12deg) scale(1.18)',filter:'brightness(2.2) drop-shadow(0 0 28px #ffe08a)'},{transform:'translateY(-28px) rotate(8deg) scale(1.05)',filter:'brightness(1.6)'},{transform:'translateY(-80px) scale(.6)',opacity:0}],{duration:720,easing:'cubic-bezier(.15,.7,.25,1)'});}flash.animate([{opacity:0},{opacity:.95,offset:.2},{opacity:0}],{duration:550,easing:'ease-out'}).onfinish=()=>flash.remove();setTimeout(()=>{openingPacks=false;render();$('.pack-results')?.scrollIntoView({behavior:'smooth',block:'center'});schedulePackAutoReveal();},S.settings.motion?760:40);return}"""
    app = app[: m.start()] + new_open + app[m.end() :]
    changes.append("open-packs dissect+flash")

# Add schedulePackAutoReveal function near showReveal
if "function schedulePackAutoReveal" not in app:
    inject_fn = """
let packAutoTimer=null;
function schedulePackAutoReveal(){clearTimeout(packAutoTimer);if(!packCards||!packCards.length||S.settings.packAutoReveal===false||!S.settings.motion)return;const pending=[...packCards.keys()].filter(i=>!revealed.has(i));if(!pending.length)return;const i=pending[Math.floor(Math.random()*pending.length)];packAutoTimer=setTimeout(()=>{if(!packCards||revealed.has(i)){schedulePackAutoReveal();return}revealed.add(i);cue('reward');const el=document.querySelector('.pack-result[data-index=\"'+i+'\"]')||document.querySelectorAll('.pack-result')[i];if(el){el.classList.add('revealed');el.setAttribute('aria-label','Examiner la carte '+(i+1));}else render();schedulePackAutoReveal();},2000)}
function showReveal"""
    if "function showReveal" in app:
        app = app.replace("function showReveal", inject_fn, 1)
        changes.append("schedulePackAutoReveal fn")

# Stop auto on manual reveal - enhance pack-reveal already adds to revealed; reschedule
m = re.search(r"if\(a==='pack-reveal'\)\{[^}]+return\}", app)
if m and "schedulePackAutoReveal" not in m.group(0):
    new_pr = """if(a==='pack-reveal'){const i=Number(el.dataset.index);if(revealed.has(i)){const o=packCards[i];showInspect(o.id,o.finish)}else{revealed.add(i);cue('reward');el.classList.add('revealed');el.setAttribute('aria-label','Examiner la carte '+(i+1));schedulePackAutoReveal()}return}"""
    app = app[: m.start()] + new_pr + app[m.end() :]
    changes.append("pack-reveal reschedule")

# Bind pack-auto-reveal + settings-pack-auto checkboxes after render
# Find hydrate or render end / change listeners
if "settings-pack-auto" in app or "pack-auto-reveal" in app:
    # add listener block near existing settings listeners
    if "pack-auto-reveal" not in app[app.rfind("addEventListener") - 500 :] or True:
        bind = """
document.addEventListener('change',e=>{
  if(e.target?.id==='pack-auto-reveal'||e.target?.id==='settings-pack-auto'){
    S.settings.packAutoReveal=!!e.target.checked;save();
    if(S.settings.packAutoReveal)schedulePackAutoReveal();else clearTimeout(packAutoTimer);
  }
},true);
"""
        if "pack-auto-reveal')||e.target" not in app and "id==='pack-auto-reveal'" not in app:
            # inject before root click listener
            if "root.addEventListener('click'" in app:
                app = app.replace("root.addEventListener('click'", bind + "\nroot.addEventListener('click'", 1)
                changes.append("pack auto change listener")

# ========== 8) Event scenes with dedicated assets ==========
# Map event id -> scene art
old_event = "function event(){const r=R();return `${hud()}<section class=\"event-scene panel\" style=\"--scene:url('${runScene(r)}')\">"
# replace runScene with eventArt
if "function eventArt" not in app:
    event_art_fn = (
        "const EVENT_ART={spring:'assets/v24/scenes/event-shrine.webp',forge:'assets/v24/scenes/act-forge.webp',"
        "crossing:'assets/v24/scenes/event-ambush.webp',recruit:'assets/v24/scenes/event-mirror.webp',"
        "rest:'assets/v24/scenes/act-moons.webp'};"
        "function eventArt(r){return EVENT_ART[r.event?.id]||EVENT_ART.spring||runScene(r);}\n"
    )
    app = app.replace("function event()", event_art_fn + "function event()", 1)
    changes.append("eventArt map")

app = app.replace(
    "function event(){const r=R();return `${hud()}<section class=\"event-scene panel\" style=\"--scene:url('${runScene(r)}')\">",
    "function event(){const r=R();return `${hud()}<section class=\"event-scene panel\" style=\"--scene:url('${eventArt(r)}')\">",
    1,
)
# rest scene
app = app.replace(
    "function rest(){return `${hud()}<section class=\"event-scene panel rest\" style=\"--scene:url('${runScene(R())}')\">",
    "function rest(){return `${hud()}<section class=\"event-scene panel rest\" style=\"--scene:url('${EVENT_ART.rest||runScene(R())}')\">",
    1,
)
changes.append("event/rest scenes")

# ========== 9) Combat animations upgrade ==========
old_anim = None
m = re.search(r"function animateBattle\(e\)\{.*?cue\('hit'\);\}", app, re.S)
if m:
    new_anim = r"""function animateBattle(e){const a=$(`[data-unit="${e.actor}"]`),t=$(`[data-unit="${e.target}"]`),heal=['heal','regen','team_heal'].includes(e.type),hit=['hit','critical','skill_hit','counter_hit','dot'].includes(e.type);const dmg=Number(e.damage)||0;const heavy=hit&&(e.type==='critical'||dmg>=80);const brutal=hit&&dmg>=140;if(hit&&a&&t&&a!==t&&S.settings.motion&&!matchMedia('(prefers-reduced-motion: reduce)').matches){const ar=a.getBoundingClientRect(),tr=t.getBoundingClientRect(),dx=(tr.left-ar.left)*.72,dy=(tr.top-ar.top)*.55;a.style.zIndex=20;a.animate([{transform:'translate(0,0) scale(1)'},{transform:`translate(${dx}px,${dy}px) scale(${heavy?1.28:1.16}) rotate(${heavy?-6:0}deg)`,offset:.38},{transform:'translate(0,0) scale(1)'}],{duration:Math.max(160,heavy?680:520)/S.settings.speed,easing:'cubic-bezier(.12,.8,.2,1)'}).onfinish=()=>a.style.zIndex='';t.animate([{transform:'translateX(0)',filter:'brightness(1)'},{transform:`translateX(${heavy?22:13}px) scale(${heavy?1.04:1})`,filter:`brightness(${heavy?2.6:2})`},{transform:'translateX(-10px)'},{transform:'translateX(0)',filter:'brightness(1)'}],{duration:Math.max(160,heavy?560:450)/S.settings.speed,delay:90/S.settings.speed});if(heavy){const ring=document.createElement('div');ring.className='impact-ring'+(brutal?' brutal':'');t.append(ring);setTimeout(()=>ring.remove(),700);document.body.classList.add(brutal?'screen-shake-hard':'screen-shake');setTimeout(()=>document.body.classList.remove('screen-shake','screen-shake-hard'),brutal?420:280);const slash=document.createElement('div');slash.className='attack-slash';t.append(slash);setTimeout(()=>slash.remove(),480);}}
const target=t||a;const showFloat=hit||heal||e.type==='ko'||e.type==='shield'||e.type==='critical'||(e.type==='skip'&&e.message)||(typeof e.damage==='number'&&e.damage>0);if(target&&showFloat){const n=document.createElement('span');n.className='damage-float '+(heal?'heal':e.type==='shield'?'shield':(e.type==='critical'||heavy)?'crit':'')+(brutal?' mega':'');n.textContent=e.type==='ko'?'K.O.':heal?'+'+(e.amount||e.healing||'Soin'):dmg?'−'+dmg:e.type==='shield'?'Bouclier':e.type==='skip'?'Interrompu':e.type==='critical'?'CRITIQUE':'';if(n.textContent){target.append(n);setTimeout(()=>n.remove(),brutal?1600:1100)}if(heal||e.type==='shield'){target.classList.add('flash-heal');setTimeout(()=>target.classList.remove('flash-heal'),500)}if(heavy){target.classList.add('flash-hit');setTimeout(()=>target.classList.remove('flash-hit'),400)}}if(e.type==='ko')cue('ko');else if(heal)cue('heal');else if(brutal)cue('ko');else if(hit)cue('hit');}"""
    app = app[: m.start()] + new_anim + app[m.end() :]
    changes.append("combat FX upgraded")
else:
    changes.append("animateBattle pattern miss")

# ========== 10) Inventory face -> card for better preview ==========
# Replace face() in inventory unit button with compact card
old_inv_face = "${face(c.byId.get(u.cardId))}"
# only in inventoryMarkup - careful of multiple
inv_i = app.find("function inventoryMarkup")
if inv_i >= 0 and old_inv_face in app[inv_i : inv_i + 900]:
    chunk = app[inv_i : inv_i + 900]
    chunk2 = chunk.replace(
        "${face(c.byId.get(u.cardId))}",
        "${card(c.byId.get(u.cardId),{finish:u.finish||'black',unit:u,inspect:false,compact:true})}",
        1,
    )
    app = app[:inv_i] + chunk2 + app[inv_i + 900 :]
    changes.append("inventory card preview")

# ========== Write CSS ==========
css_extra = """

/* === ROUND 3 polish === */
/* remove blur bar on card tops */
.v21-face .v21-card-top{
  backdrop-filter:none!important;
  -webkit-backdrop-filter:none!important;
  background:transparent!important;
}
.v22-special-mark, .v21-special-mark{display:none!important}

/* home pack shiny */
.home-pack-shiny{
  position:relative;
  overflow:hidden;
  animation:pack-float 3.2s ease-in-out infinite;
}
.home-pack-shiny img{
  height:200px!important;
  width:140px!important;
  object-fit:contain!important;
  filter:drop-shadow(0 0 18px #ffd56acc)!important;
  animation:pack-shine-tilt 4s ease-in-out infinite;
}
.home-pack-shiny::after{
  content:'';
  position:absolute;inset:-20%;
  background:linear-gradient(115deg,transparent 40%,#fff8 48%,transparent 56%);
  animation:pack-sheen 2.8s linear infinite;
  pointer-events:none;
}
@keyframes pack-float{50%{transform:translateY(-8px)}}
@keyframes pack-shine-tilt{0%,100%{transform:rotate(6deg)}50%{transform:rotate(12deg) scale(1.04)}}
@keyframes pack-sheen{from{transform:translateX(-40%)}to{transform:translateX(40%)}}

/* pack shelf previews */
.pack-choice img{
  width:100%!important;
  max-width:180px!important;
  height:auto!important;
  min-height:210px!important;
  aspect-ratio:2/3!important;
  object-fit:contain!important;
  object-position:center!important;
}
.pack-choice.selected img{
  max-width:200px!important;
  filter:drop-shadow(0 0 22px #e9b957cc) brightness(1.08)!important;
}
.pack-spot .big-pack, .big-pack{
  width:min(240px,70%)!important;
  height:auto!important;
  min-height:320px!important;
  max-height:420px!important;
  object-fit:contain!important;
  object-position:center center!important;
  margin:18px auto!important;
  display:block!important;
  rotate:0deg!important;
  filter:drop-shadow(0 0 28px #e9b95799)!important;
}
.pack-layout{
  align-items:start;
}
.pack-spot{
  display:flex!important;
  flex-direction:column!important;
  align-items:center!important;
  justify-content:flex-start!important;
  text-align:center!important;
}
.pack-auto-check{display:flex;gap:8px;align-items:center;justify-content:center;margin:10px 0;font-size:12px;color:#d7c7a0}
.pack-flash{
  position:fixed;inset:0;z-index:400;pointer-events:none;
  background:radial-gradient(circle,#fffceebb,#ffd56a55 35%,transparent 70%);
  opacity:0;
}
.pack-dissect{transform-origin:center bottom}
.pack-results-grid{
  grid-template-columns:repeat(auto-fit,minmax(140px,1fr))!important;
  gap:18px!important;
  max-width:1100px;
  margin:0 auto;
}
.pack-result{min-height:210px}

/* worlds / modes center */
.world-layout{
  display:grid!important;
  grid-template-columns:minmax(0,1.1fr) minmax(320px,0.9fr)!important;
  gap:22px!important;
  align-items:start!important;
  max-width:1200px;
  margin:0 auto;
}
.world-detail, .setup-panel, .mode-focus{
  scroll-margin-top:24px;
}
.world-detail.sticky-cta, .setup-panel.sticky-cta{
  position:sticky;
  top:16px;
}
.world-detail .dual-cta, .mode-focus .dual-cta, .setup-panel .dual-cta{
  justify-content:center!important;
  width:100%;
}
.mode-focus{
  display:grid!important;
  grid-template-columns:140px 1fr!important;
  gap:18px!important;
  align-items:center!important;
  max-width:1000px;
  margin:22px auto 0!important;
  scroll-margin-top:20px;
}
.mode-focus .actions, .mode-focus .dual-cta{
  grid-column:1/-1;
}

/* mystery V14 */
.v14-mystery, .a-mystery.v14-mystery{
  aspect-ratio:2/3;
  display:flex;
  flex-direction:column;
  align-items:center;
  justify-content:center;
  gap:10px;
  text-align:center;
  padding:18px 14px;
  border:3px solid #d7b56a;
  border-radius:14px;
  background:
    radial-gradient(circle at 50% 30%,#3a4d6288,transparent 55%),
    linear-gradient(160deg,#1a2430,#0b121a 75%);
  color:#f3e7d2;
  box-shadow:0 12px 28px #000a, inset 0 0 30px #0005;
}
.v14-mystery .v14-mystery-orbit{
  width:78px;height:78px;border-radius:50%;
  border:2px dashed #e7c97a99;
  display:grid;place-items:center;
  animation:mystery-spin 10s linear infinite;
}
.v14-mystery .v14-mystery-orbit span{
  font:italic 900 40px/1 serif;color:#ffe7a8;
  text-shadow:0 0 16px #f0c35a99;
}
.v14-mystery small{letter-spacing:.18em;font-size:9px;color:#d8c18a}
.v14-mystery h2{font:italic 800 18px/1.2 serif;margin:0;color:#fff1c9}
.v14-mystery p{font-size:11px;opacity:.85;max-width:16ch}
.v14-mystery strong{color:#f0d48a;font-size:12px;margin-top:6px}

/* inventory card previews */
.inventory-unit .v21-face, .inventory-unit .v44-card-shell{
  width:72px!important;
  min-width:72px;
  flex-shrink:0;
}
.inventory-gear .v21-face, .inventory-gear .v44-card-shell{
  width:100%!important;
  max-width:160px;
  margin:0 auto 8px;
}
.inventory-gear>div{
  display:flex;
  flex-direction:column;
  align-items:center;
}
.inspect-layout .v21-face, .inspect-layout .v44-card-shell{
  width:100%!important;
  max-width:280px;
  margin:0 auto;
}
.inspect-layout .v21-card-art img{
  object-fit:cover!important;
  object-position:50% 18%!important;
}

/* combat impact */
.damage-float{
  font-size:clamp(34px,4.5vw,56px)!important;
  font-weight:900!important;
  z-index:40!important;
  text-shadow:0 3px 0 #4a1020,0 0 22px #ff6a4aaa!important;
}
.damage-float.crit{
  font-size:clamp(42px,5.5vw,68px)!important;
  color:#ffe7a8!important;
  text-shadow:0 3px 0 #5b1523,0 0 28px #ffd35acc!important;
}
.damage-float.mega{
  font-size:clamp(52px,7vw,84px)!important;
  animation:damage-rise-mega 1.35s forwards!important;
}
.damage-float.heal{font-size:clamp(30px,4vw,48px)!important}
@keyframes damage-rise-mega{
  0%{opacity:0;transform:translate(-50%,20px) scale(.7)}
  25%{opacity:1;transform:translate(-50%,-20px) scale(1.25)}
  100%{opacity:0;transform:translate(-50%,-110px) scale(1.05)}
}
.flash-hit{filter:brightness(1.8) saturate(1.4)!important}
.impact-ring{
  position:absolute;left:50%;top:45%;width:20px;height:20px;border-radius:50%;
  border:3px solid #ffe08a;transform:translate(-50%,-50%);
  animation:impact-pop .55s ease-out forwards;pointer-events:none;z-index:35;
}
.impact-ring.brutal{border-color:#ff7a6a;box-shadow:0 0 24px #ff5a4a}
@keyframes impact-pop{to{width:140px;height:140px;opacity:0;border-width:1px}}
.attack-slash{
  position:absolute;left:10%;right:10%;top:40%;height:4px;
  background:linear-gradient(90deg,transparent,#fff,#ffe08a,#fff,transparent);
  transform:rotate(-28deg);animation:slash-fade .4s ease-out forwards;
  pointer-events:none;z-index:36;box-shadow:0 0 12px #fff8;
}
@keyframes slash-fade{from{opacity:1;transform:rotate(-28deg) scaleX(.2)}to{opacity:0;transform:rotate(-28deg) scaleX(1.2)}}
.screen-shake{animation:shake .28s linear}
.screen-shake-hard{animation:shake-hard .4s linear}
@keyframes shake{0%,100%{transform:translate(0)}25%{transform:translate(-4px,2px)}50%{transform:translate(5px,-2px)}75%{transform:translate(-3px,1px)}}
@keyframes shake-hard{0%,100%{transform:translate(0)}20%{transform:translate(-8px,3px)}40%{transform:translate(9px,-4px)}60%{transform:translate(-6px,2px)}80%{transform:translate(5px,-2px)}}

.event-scene{
  background:
    linear-gradient(#09152caa,#09152cf2),
    var(--scene) center/cover no-repeat!important;
  border:1px solid #d4b27366;
  min-height:560px;
}
"""

marker = "/* === ROUND 3 polish === */"
if marker in cards_css:
    cards_css = cards_css[: cards_css.find(marker)] + css_extra
else:
    cards_css = cards_css + "\n" + css_extra
changes.append("css round3")

# Also force-remove blur in face bundle
face_css2 = re.sub(
    r"\.v21-face\s+\.v21-card-top\{backdrop-filter:blur\([^)]+\)\}",
    ".v21-face .v21-card-top{backdrop-filter:none}",
    face_css,
)
if face_css2 != face_css:
    face_css = face_css2
    changes.append("face blur removed")
else:
    face_css = face_css + "\n.v21-face .v21-card-top{backdrop-filter:none!important;-webkit-backdrop-filter:none!important;background:transparent!important}\n"
    changes.append("face blur override appended")

# ========== Restore pack arts from V23 if available ==========
v23 = Path(r"C:\Users\User\Downloads\KI_ARENA_V23_LOCAL\KI_ARENA_V23_LOCAL")
restored = 0
if v23.exists():
    for w in ["berserk", "db", "hxh", "jojo", "naruto", "onepiece"]:
        for kind in ["pack-closed.webp", "pack-open.webp"]:
            # prefer assets/worlds path
            srcs = [
                v23 / "assets" / "worlds" / w / kind,
                v23 / "dist-cf" / "assets" / "worlds" / w / kind,
            ]
            # also search shallow
            hits = list((v23 / "assets").glob(f"**/worlds/{w}/{kind}")) if (v23 / "assets").exists() else []
            srcs.extend(hits)
            dst = V44 / "assets" / "worlds" / w / kind
            best = None
            for s in srcs:
                if s.exists() and s.stat().st_size > 20000:
                    if best is None or s.stat().st_size > best.stat().st_size:
                        best = s
            if best and dst.exists():
                # only replace if different and source looks better or current is small/same-ish wrong
                if hashlib.md5(best.read_bytes()).hexdigest() != hashlib.md5(dst.read_bytes()).hexdigest():
                    # Prefer unique larger arts; for db/hxh/naruto/onepiece current ~45k may be weak
                    if best.stat().st_size >= dst.stat().st_size or dst.stat().st_size < 60000:
                        shutil.copy2(best, dst)
                        restored += 1
changes.append(f"packs restored {restored}")

# Also try V31/V28 paths quickly
for ver_root in [
    Path(r"C:\Users\User\Downloads\KI_ARENA_V31"),
    Path(r"C:\Users\User\Downloads\KI_ARENA_V28"),
    Path(r"C:\Users\User\Downloads\KI_ARENA_V30"),
]:
    if not ver_root.exists():
        continue
    for w in ["berserk", "db", "hxh", "jojo", "naruto", "onepiece"]:
        for kind in ["pack-closed.webp", "pack-open.webp"]:
            hits = list(ver_root.glob(f"**/assets/worlds/{w}/{kind}"))
            dst = V44 / "assets" / "worlds" / w / kind
            for s in hits:
                if s.exists() and s.stat().st_size > dst.stat().st_size + 5000:
                    shutil.copy2(s, dst)
                    restored += 1

# write files
app_p.write_text(app, encoding="utf-8")
eng_p.write_text(eng, encoding="utf-8")
cards_p.write_text(cards, encoding="utf-8")
css_cards.write_text(cards_css, encoding="utf-8")
if css_face.exists():
    css_face.write_text(face_css, encoding="utf-8")

# syntax checks
for label, p in [("app", app_p), ("eng", eng_p), ("cards", cards_p)]:
    r = subprocess.run(["node", "--check", str(p)], capture_output=True, text=True)
    print(label, "syntax", r.returncode, (r.stderr or "OK")[:250])

(OUT / "_round3_changes.json").write_text(
    __import__("json").dumps(changes, indent=2, ensure_ascii=False), encoding="utf-8"
)
print("CHANGES:")
for c in changes:
    print(" -", c)
