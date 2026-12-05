# -*- coding: utf-8 -*-
"""Apply punch-list: CTA center, packs restore, wav SFX, KO anim, inventory art, FX gallery."""
from pathlib import Path
import re
import shutil

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OLD = Path(r"C:\Users\User\Downloads\KI_ARENA_V40_EXTRACT\KI_ARENA_V40")
report = []

# ---------- 1) Restore pack arts from V40 ----------
copied = 0
for world in ["db", "hxh", "naruto", "onepiece", "jojo", "berserk"]:
    for kind in ["pack-closed.webp", "pack-open.webp"]:
        src = OLD / "assets" / "worlds" / world / kind
        dst = G / "assets" / "worlds" / world / kind
        if src.exists():
            shutil.copy2(src, dst)
            copied += 1
            report.append(f"pack {world}/{kind} <- V40 ({src.stat().st_size}b)")
        else:
            report.append(f"MISSING old pack {src}")
report.append(f"packs copied: {copied}")

# ---------- 2) Restore object / recovered art assets if older copies exist ----------
# Copy assets/v43 object images and any shared object folders that exist in OLD
obj_copied = 0
for sub in ["assets/v43", "assets/objects", "assets/v47/recovered"]:
    src_root = OLD / sub
    dst_root = G / sub
    if not src_root.exists():
        report.append(f"skip restore {sub} (no old root)")
        continue
    for src in src_root.rglob("*"):
        if not src.is_file():
            continue
        if src.suffix.lower() not in {".webp", ".png", ".jpg", ".jpeg", ".svg"}:
            continue
        rel = src.relative_to(OLD)
        dst = G / rel
        # Prefer older file when destination missing OR destination looks like a bad scrape (much larger RGBA dumps for packs already handled)
        if not dst.exists() or (dst.stat().st_size != src.stat().st_size and "pack-" not in src.name):
            # For inventory object arts: if dst missing, copy. If both exist keep current unless dst is placeholder tiny?
            if not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                obj_copied += 1
report.append(f"object/missing arts copied: {obj_copied}")

# Also sync object-art referenced paths from OLD if present under same relative path
oa = (G / "src/v43/object-art.js").read_text(encoding="utf-8")
paths = re.findall(r'path:\s*["\']([^"\']+)["\']', oa)
if not paths:
    paths = re.findall(r'"path"\s*:\s*"([^"]+)"', oa)
miss_fixed = 0
for p in paths:
    dst = G / p
    src = OLD / p
    if not dst.exists() and src.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        miss_fixed += 1
report.append(f"object-art paths: {len(paths)}; fixed missing from V40: {miss_fixed}")

# ---------- 3) CSS: CTA center + KO stamp/fall ----------
css_append = r"""

/* === punchlist: CTA Jouer/Reprendre always centered (modes / mondes / setup) === */
.actions.dual-cta,
.dual-cta,
.mode-focus .dual-cta,
.world-detail .dual-cta,
.setup-panel .dual-cta{
  display:flex!important;
  flex-wrap:wrap!important;
  justify-content:center!important;
  align-items:center!important;
  width:100%!important;
  margin-left:auto!important;
  margin-right:auto!important;
  gap:14px!important;
  text-align:center!important;
}
.mode-focus{
  display:flex!important;
  flex-direction:column!important;
  align-items:center!important;
  text-align:center!important;
  gap:18px!important;
  max-width:1000px!important;
  margin:22px auto 0!important;
  grid-template-columns:none!important;
}
.mode-focus .mode-focus-art{
  width:min(720px,100%)!important;
  order:0!important;
}
.mode-focus > div:not(.mode-focus-art):not(.actions):not(.dual-cta){
  order:1!important;
  max-width:640px!important;
  width:100%!important;
}
.mode-focus .actions,
.mode-focus .dual-cta{
  order:2!important;
  grid-column:auto!important;
  margin-top:8px!important;
  margin-bottom:0!important;
}
.world-detail .dual-cta,
.setup-panel .dual-cta{
  order:0!important;
}
.dual-cta .button.primary.play-xl,
.dual-cta button.primary.play-xl,
.mode-focus .button.primary.play-xl,
.mode-focus button.primary.play-xl,
.world-detail .button.primary.play-xl,
.world-detail button.primary.play-xl,
.setup-panel .button.primary.play-xl,
.setup-panel button.primary.play-xl{
  min-width:min(240px,46vw)!important;
  margin-left:0!important;
  margin-right:0!important;
  display:inline-flex!important;
  justify-content:center!important;
}

/* === punchlist: KO — darken, stamp, then vanish === */
.fighter{position:relative}
.fighter .ko-stamp{
  position:absolute;left:50%;top:42%;z-index:20;pointer-events:none;
  translate:-50% -50%;rotate:-14deg;
  font:800 42px/1 "Arena Display",Impact,sans-serif;letter-spacing:.04em;
  color:#fff0d0;padding:6px 16px;
  border-top:4px solid #eedbc1;border-bottom:4px solid #eedbc1;
  background:#682f30ee;box-shadow:0 4px 0 #162634,0 8px 22px #000a;
  text-shadow:0 3px #332a32;opacity:0;transform:scale(.6);
}
.fighter.fallen .ko-stamp,
.fighter.ko-out .ko-stamp{
  animation:koStamp47 .55s cubic-bezier(.2,.85,.3,1) forwards;
}
.fighter.fallen .cin47,
.fighter.ko-out .cin47{
  filter:grayscale(1) brightness(.38)!important;
  transition:filter .35s ease;
}
.fighter.fallen.ko-out{
  animation:koVanish47 1.15s ease forwards;
}
.fighter.fallen .battle-hp i{width:0!important}
@keyframes koStamp47{
  0%{opacity:0;transform:scale(.55) rotate(-24deg)}
  55%{opacity:1;transform:scale(1.08) rotate(-12deg)}
  100%{opacity:1;transform:scale(1) rotate(-14deg)}
}
@keyframes koVanish47{
  0%{opacity:1;transform:none;filter:none}
  40%{opacity:1;transform:scale(.98);filter:grayscale(.7) brightness(.5)}
  100%{opacity:0;transform:translateY(22px) scale(.86);filter:grayscale(1) brightness(.25);pointer-events:none}
}
@media (prefers-reduced-motion:reduce){
  .fighter.fallen.ko-out{animation:none;opacity:.35;filter:grayscale(1)}
  .fighter .ko-stamp{opacity:1;transform:none}
}
"""

cards_css = G / "src/v44/cards.css"
text = cards_css.read_text(encoding="utf-8")
marker = "/* === punchlist: CTA Jouer/Reprendre"
if marker in text:
    # replace previous punchlist block if re-run
    text = re.sub(r"\n/\* === punchlist: CTA Jouer/Reprendre[\s\S]*$", "", text)
cards_css.write_text(text.rstrip() + "\n" + css_append, encoding="utf-8")
report.append("cards.css CTA+KO appended")

# Also strengthen fallen in game47
g47 = G / "src/v47/game.css"
g47t = g47.read_text(encoding="utf-8")
if "koVanish47" not in g47t:
    g47.write_text(g47t.rstrip() + "\n.fighter.fallen{opacity:1}\n.fighter.fallen.ko-out{pointer-events:none}\n", encoding="utf-8")
    report.append("game47 fallen tweak")

# ---------- 4) Patch app.js: wav SFX + KO stamp + FX gallery + art fallback ----------
app_path = G / "src/v40/app.js"
app = app_path.read_text(encoding="utf-8")

# 4a) Replace cue() with wav-first mapping
old_cue_start = "function cue(type){if(!S.settings.sound)return;try{if(sound47(audioContext(),type))return}catch{}"
if "SFX_WAV" not in app:
    new_cue = r"""const SFX_WAV={click:'tap',menu:'tap',map:'tap',tap:'tap',punch:'impact',hit:'impact',slash:'impact',critical:'impact',counter:'impact',multi:'impact',blast:'impact',dot:'whoosh',control:'charge',buff:'charge',aura:'ultimate',beam:'energy',heal:'heal',revive:'heal',shield:'shield',ko:'ko',low:'tap',combat:'whoosh',boss:'ultimate',event:'whoosh',reward:'ultimate',pack:'whoosh',ultimate:'ultimate',status:'charge',skill:'energy',skill_hit:'energy',counter_hit:'impact',phase:'ultimate',cleanse:'heal',dodge:'whoosh',reveal0:'energy',reveal1:'energy',reveal2:'energy',reveal3:'charge',reveal4:'charge',reveal5:'ultimate',reveal6:'ultimate',rest:'heal'};
const sfxPool=new Map();
function playWav(name,vol=.24){try{let a=sfxPool.get(name);if(!a){a=new Audio(`assets/sfx/${name}.wav`);sfxPool.set(name,a)}const s=a.cloneNode();s.volume=vol;s.play().catch(()=>{});return true}catch{return false}}
function cue(type){if(!S.settings.sound)return;const wav=SFX_WAV[type];if(wav){const heavy=type==='ko'||type==='ultimate'||type==='boss'||type==='aura';if(playWav(wav,heavy?0.37:0.24)){try{sound47(audioContext(),type)}catch{}return}}try{if(sound47(audioContext(),type))return}catch{}"""
    if old_cue_start not in app:
        raise SystemExit("cue() start not found")
    app = app.replace(old_cue_start, new_cue, 1)
    report.append("cue() wav wiring installed")
else:
    report.append("cue() already has SFX_WAV")

# 4b) KO stamp in fightUnit + paintBattle
old_fight = """function fightUnit(f){const h=ALL.byId.get(f.cardId);return `<div class="fighter ${!f.alive?'fallen':''} ${f.team==='B'?'enemy':''}" data-unit="${f.uid}">${card(h,{unit:{attack:f.atk,maxHp:f.maxHp,hp:f.hp,speed:f.speed},compact:true,inspect:false})}<div class="battle-hp"><i style="width:${f.hp/f.maxHp*100}%"></i></div><div class="fighter-meta"><span class="hp-number">${f.hp}/${f.maxHp}</span><span class="shield-number">${f.shield?'⬡ '+f.shield:''}</span></div><div class="status-list">${(f.statuses||[]).slice(0,5).map(s=>`<span title="${esc(s.type)}">${statusName(s.type)}</span>`).join('')}${!f.alive?'<b>K.O.</b>':''}</div></div>`}"""
new_fight = """function fightUnit(f){const h=ALL.byId.get(f.cardId);return `<div class="fighter ${!f.alive?'fallen ko-out':''} ${f.team==='B'?'enemy':''}" data-unit="${f.uid}">${card(h,{unit:{attack:f.atk,maxHp:f.maxHp,hp:f.hp,speed:f.speed},compact:true,inspect:false})}${!f.alive?'<span class="ko-stamp" aria-hidden="true">K.O.</span>':''}<div class="battle-hp"><i style="width:${f.hp/f.maxHp*100}%"></i></div><div class="fighter-meta"><span class="hp-number">${f.hp}/${f.maxHp}</span><span class="shield-number">${f.shield?'⬡ '+f.shield:''}</span></div><div class="status-list">${(f.statuses||[]).slice(0,5).map(s=>`<span title="${esc(s.type)}">${statusName(s.type)}</span>`).join('')}${!f.alive?'<b>K.O.</b>':''}</div></div>`}"""
if old_fight in app:
    app = app.replace(old_fight, new_fight, 1)
    report.append("fightUnit KO stamp")
else:
    report.append("WARN fightUnit pattern mismatch")

# Inject KO stamp spawn inside paintBattle loop when unit dies
ko_inject = """el.classList.toggle('fallen',!f.alive);if(!f.alive){el.classList.add('ko-out');if(!el.querySelector('.ko-stamp')){const stamp=document.createElement('span');stamp.className='ko-stamp';stamp.setAttribute('aria-hidden','true');stamp.textContent='K.O.';el.append(stamp)}}else{el.classList.remove('ko-out');el.querySelector('.ko-stamp')?.remove()}"""
if "ko-stamp" not in app.split("function paintBattle")[1][:1800]:
    app = app.replace(
        "el.classList.toggle('fallen',!f.alive);",
        ko_inject,
        1,
    )
    report.append("paintBattle KO stamp")
else:
    report.append("paintBattle already stamps KO")

# 4c) Inventory / gear art: prefer real object path then portrait
old_art = "function art(h){return h?.category||h?.params?gearSvg({...h,category:h.category||'relique'}):h?.portrait}"
new_art = "function art(h){if(!h)return '';if(h.category||h.params){const p=gearSvg({...h,category:h.category||'relique'});if(p&&!String(p).includes('missing-object'))return p;return h.portrait||p||'assets/v43/missing-object.webp'}return h.portrait||''}"
if old_art in app:
    app = app.replace(old_art, new_art, 1)
    report.append("art() inventory fallback improved")
else:
    report.append("WARN art() pattern mismatch")

# 4d) FX gallery inside atelier
old_atelier_end = """</div><h2>Équipements & bonus</h2><div class="atelier-grid gear-gallery">${gear.flatMap(g=>['black','white','gold'].map(f=>`<button class="design-tile panel" data-action="inspect" data-id="${esc(g.id)}" data-finish="${f}"><span class="eyebrow">${esc(g.category||'objet')} · ${f==='gold'?'Dorée':f==='white'?'Blanche':'Noire'}</span>${card(g,{finish:f,inspect:false})}</button>`)).join('')}</div></div>`}"""
fx_block = """</div><h2>Équipements & bonus</h2><div class="atelier-grid gear-gallery">${gear.flatMap(g=>['black','white','gold'].map(f=>`<button class="design-tile panel" data-action="inspect" data-id="${esc(g.id)}" data-finish="${f}"><span class="eyebrow">${esc(g.category||'objet')} · ${f==='gold'?'Dorée':f==='white'?'Blanche':'Noire'}</span>${card(g,{finish:f,inspect:false})}</button>`)).join('')}</div><h2>Galerie des effets de combat</h2><p class="atelier-fx-note">Chaque famille est branchée aux sons d’impact et aux visuels d’attaque.</p><div class="atelier-grid fx-gallery">${[['punch','Frappe'],['slash','Tranchant'],['beam','Rayon'],['multi','Rafale'],['blast','Explosion'],['critical','Critique'],['counter','Riposte'],['heal','Soin'],['shield','Bouclier'],['dot','DoT'],['control','Contrôle'],['buff','Boost'],['aura','Aura / Ultimate'],['ko','K.O.'],['revive','Résurrection']].map(([fam,label])=>`<button class="design-tile panel fx-tile" data-action="preview-fx" data-fx="${fam}"><span class="eyebrow">FX · ${label}</span><span class="fx-swatch fx-${fam}"></span><b>${label}</b><small>Son + visuel</small></button>`).join('')}</div></div>`}"""
if "preview-fx" not in app:
    if old_atelier_end in app:
        app = app.replace(old_atelier_end, fx_block, 1)
        report.append("atelier FX gallery markup")
    else:
        report.append("WARN atelier end pattern mismatch")
else:
    report.append("FX gallery already present")

# 4e) Wire preview-fx action in click handler
# Find a typical action switch pattern
if "preview-fx" not in app or "data-fx" not in app.split("preview-fx")[-1][:200]:
    # insert handler near other actions
    needle = "if(a==='inspect')"
    # try several
    inserted = False
    for needle in [
        "if(act==='inspect')",
        "if(a==='inspect')",
        "case 'inspect':",
        "if(action==='inspect')",
    ]:
        if needle in app and "preview-fx" not in app[app.find(needle) - 80 : app.find(needle) + 40]:
            pass
    # Better: find click dispatcher
    m = re.search(r"const a=t\.dataset\.action|const act=|action=t\.dataset\.action", app)
    report.append(f"action dispatcher hint: {m.group() if m else 'none'}")

app_path.write_text(app, encoding="utf-8")

# Find and patch action handler more carefully in a second pass
app = app_path.read_text(encoding="utf-8")
# Look for patterns like: if(a==='page')
handlers = list(re.finditer(r"if\(a==='([^']+)'\)", app))
report.append("actions sample: " + ", ".join(h.group(1) for h in handlers[:25]))

# Insert preview-fx before first if(a===
fx_handler = (
    "if(a==='preview-fx'){const fam=t.dataset.fx||'punch';const fake={type:fam==='ko'?'ko':fam==='heal'?'heal':fam==='shield'?'shield':fam==='revive'?'revive':fam==='critical'?'critical':fam==='counter'?'counter_hit':fam==='buff'?'buff':fam==='control'?'status':fam==='dot'?'dot':fam==='aura'?'ultimate':fam==='beam'||fam==='blast'||fam==='multi'||fam==='slash'?'skill_hit':'hit',message:'Galerie · '+fam,damage:fam==='heal'||fam==='shield'?0:120,tactic:fam,effect:fam};const profile=attackProfile(fake,{universe:S.world,rarity7:'rare'});cue(fam);const host=t;animate47(fake,host,host,profile,{speed:S.settings.speed,motion:S.settings.motion});return;}"
)
if "preview-fx'){" not in app and "a==='preview-fx'" not in app:
    # place right after action extracted
    m = re.search(r"const a=([^;]+);", app[app.find("root.addEventListener('click'") : app.find("root.addEventListener('click'") + 800])
    # simpler: replace a known early action
    for key in ["if(a==='page')", "if(a==='click')", "if(a==='toast')"]:
        idx = app.find(key)
        if idx > 0:
            app = app[:idx] + fx_handler + app[idx:]
            report.append(f"preview-fx handler inserted before {key}")
            break
    else:
        # try dataset.action block
        idx = app.find("dataset.action")
        chunk = app[idx : idx + 1500]
        m2 = re.search(r"if\(a===", chunk)
        if m2:
            at = idx + m2.start()
            app = app[:at] + fx_handler + app[at:]
            report.append("preview-fx handler inserted via dataset.action")
        else:
            report.append("WARN could not insert preview-fx handler")
else:
    report.append("preview-fx handler exists")

app_path.write_text(app, encoding="utf-8")

# ---------- 5) Expand experience.js sound47 aliases for hit/skill mapping ----------
exp_path = G / "src/v47/experience.js"
exp = exp_path.read_text(encoding="utf-8")
if "hit:" not in exp.split("const sfx=")[1][:400]:
    exp = exp.replace(
        "const sfx={\n punch:",
        "const sfx={\n hit:[['triangle',155,42,.16,.17]],skill_hit:[['sawtooth',140,36,.24,.1],['triangle',430,60,.18,.1]],ultimate:[['sine',120,480,.35,.08],['triangle',240,720,.28,.05]],status:[['sine',680,170,.24,.07],['triangle',280,250,.19,.04]],skip:[['sine',680,170,.18,.05]],dodge:[['triangle',250,110,.13,.1]],phase:[['sine',120,480,.3,.08]],cleanse:[['sine',330,660,.2,.06]],\n punch:",
        1,
    )
    exp_path.write_text(exp, encoding="utf-8")
    report.append("experience.js sfx aliases added")
else:
    report.append("experience.js aliases ok")

# ---------- 6) FX swatch CSS ----------
fx_css = r"""
/* FX gallery swatches */
.fx-gallery .fx-tile{display:flex;flex-direction:column;align-items:center;gap:8px;min-height:140px;cursor:pointer}
.fx-swatch{width:72px;height:72px;border-radius:50%;display:block;box-shadow:0 0 18px #0008,inset 0 0 12px #fff3}
.fx-punch{background:radial-gradient(circle,#fff 0%,#e5b981 35%,transparent 70%)}
.fx-slash{background:conic-gradient(from 200deg,#fff0,#ffd27a 40%,#fff0 70%)}
.fx-beam{background:linear-gradient(90deg,transparent,#73ccff,#fff,#73ccff,transparent)}
.fx-multi{background:radial-gradient(circle at 30% 40%,#fff,#66b0ff 40%,transparent 70%),radial-gradient(circle at 70% 60%,#fff,#66b0ff 30%,transparent 65%)}
.fx-blast{background:radial-gradient(circle,#fff 0%,#ff7a4a 30%,#5a1020 70%,transparent)}
.fx-critical{background:radial-gradient(circle,#fff,#ffda7c 40%,transparent 70%)}
.fx-counter{background:radial-gradient(circle,#ffb56d,#fff 40%,transparent 70%)}
.fx-heal{background:radial-gradient(circle,#fff,#79f0ac 45%,transparent 70%)}
.fx-shield{background:radial-gradient(circle,#fff,#70d9ff 45%,transparent 70%)}
.fx-dot{background:radial-gradient(circle,#de8dd8,#4a1848 60%,transparent)}
.fx-control{background:radial-gradient(circle,#b7a5ff,#2a2048 60%,transparent)}
.fx-buff{background:radial-gradient(circle,#ffe29a,#d1a0ff 50%,transparent)}
.fx-aura{background:radial-gradient(circle,#fff0c7,#e9bb60 40%,#5a3010 75%,transparent)}
.fx-ko{background:radial-gradient(circle,#ff676b,#3a1014 55%,transparent)}
.fx-revive{background:radial-gradient(circle,#dcfca7,#79f0ac 50%,transparent)}
.atelier-fx-note{opacity:.8;margin:0 0 12px;text-align:center}
"""
ct = cards_css.read_text(encoding="utf-8")
if ".fx-gallery .fx-tile" not in ct:
    cards_css.write_text(ct.rstrip() + "\n" + fx_css, encoding="utf-8")
    report.append("fx gallery css")

out = G / "reports" / "punchlist_patch.txt"
out.write_text("\n".join(report), encoding="utf-8")
print("\n".join(report))
print("WROTE", out)
