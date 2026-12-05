# -*- coding: utf-8 -*-
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
P = Path(r"C:\Users\User\Downloads\KI_ARENA_V50_PATCH_COMBAT_AUDIO_EXTRACT")
app_path = G / "src/v40/app.js"
app = app_path.read_text(encoding="utf-8")
pat = (P / "src/v40/app.js").read_text(encoding="utf-8")
report = []

# ---- Fix broken preview-fx ----
# Restore to a working gallery preview using animate50 + sfx50 properly
m = re.search(r"if\(a==='preview-fx'\)\{[\s\S]*?return\}", app)
if m:
    new_preview = (
        "if(a==='preview-fx'){const fam=el.dataset.fx||'punch';"
        "const fake={type:fam==='ko'?'ko':fam==='heal'?'heal':fam==='shield'?'shield':fam==='revive'?'revive':"
        "fam==='critical'?'critical':fam==='counter'?'counter_hit':fam==='buff'?'buff':fam==='control'?'status':"
        "fam==='dot'?'dot':fam==='aura'?'ultimate':fam==='beam'||fam==='blast'||fam==='multi'||fam==='slash'?'skill_hit':'hit',"
        "message:'Galerie · '+fam,damage:fam==='heal'||fam==='shield'?0:120,tactic:fam,effect:fam};"
        "const profile=profile50(fake,{universe:S.world,rarity7:'rare'}||{});"
        "const speed=S.settings.speed||1,motion=!!S.settings.motion;"
        "cue(fam);"
        "try{sfx50(profile.family||fam,{speed,seed:profile.seed})}catch{}"
        "const host=el.closest('.atelier')||el;"
        "try{animate50(fake,host,host,profile,{speed,motion,extraTargets:[]});}catch{try{animate47(fake,host,host,profile)}catch{}}"
        "return}"
    )
    # profile50 signature is (e,h,gear) not (fake, opts) - for gallery use attackProfile or manual
    # Better: use attackProfile for gallery then animate50 with that profile shape
    new_preview = (
        "if(a==='preview-fx'){const fam=el.dataset.fx||'punch';"
        "const fake={type:fam==='ko'?'ko':fam==='heal'?'heal':fam==='shield'?'shield':fam==='revive'?'revive':"
        "fam==='critical'?'critical':fam==='counter'?'counter_hit':fam==='buff'?'buff':fam==='control'?'status':"
        "fam==='dot'?'dot':fam==='aura'?'ultimate':fam==='beam'||fam==='blast'||fam==='multi'||fam==='slash'?'skill_hit':'hit',"
        "message:'Galerie · '+fam,damage:fam==='heal'||fam==='shield'?0:120,tactic:fam,effect:fam,actor:'fx',target:'fx'};"
        "const profile=attackProfile(fake,{universe:S.world,rarity7:'rare'});"
        "const speed=S.settings.speed||1,motion=!!S.settings.motion;"
        "cue(fam);"
        "try{sfx50(profile.family||fam,{speed,seed:profile.seed})}catch{}"
        "const host=el;"
        "try{animate50(fake,host,host,profile,{speed,motion,extraTargets:[]});}catch{try{animate47(fake,host,host,profile)}catch{}}"
        "return}"
    )
    app = app[: m.start()] + new_preview + app[m.end() :]
    report.append("preview-fx restored with animate50")
else:
    report.append("WARN preview-fx block not found")

# ---- Replace animateBattle with V50 version (keep KO stamp logic in paintBattle) ----
old_ab = re.search(r"function animateBattle\(e\)\{[\s\S]*?\nfunction finishBattleUI", app)
new_ab = (
    "const gearIndex50=new Map(ALL.items.flatMap(g=>(g.effects||[]).map(e=>[e.key,g])));\n"
    "function animateBattle(e){\n"
    " const actor=$(`[data-unit=\"${e.actor}\"]`),target=$(`[data-unit=\"${e.target}\"]`)||actor,"
    "unit=(e.units||[]).find(u=>u.uid===e.actor),h=ALL.byId.get(unit?.cardId)||{};\n"
    " const gearKey=String(e.effect||'').match(/:g\\d+:(.+)$/)?.[1],gear=gearKey?gearIndex50.get(gearKey):null;\n"
    " const profile=profile50(e,h,gear),speed=S.settings.speed||1,"
    "motion=S.settings.motion&&!matchMedia('(prefers-reduced-motion: reduce)').matches;\n"
    " fxDelay50=motion?delay50(profile,speed):Math.max(130,420/speed);\n"
    " if(S.settings.sound){sfx50(profile.family,{speed,seed:profile.seed});"
    "if(profile.weapon&&profile.family!=='weapon')sfx50('weapon',{speed,seed:profile.seed})}\n"
    " const extraTargets=e.target==null&&['heal','shield','buff','team','cleanse'].includes(profile.family)&&unit"
    "?(e.units||[]).filter(f=>f.alive&&f.team===unit.team&&f.uid!==unit.uid).map(f=>$(`[data-unit=\"${f.uid}\"]`)):[];\n"
    " animate50(e,actor,target,profile,{speed,motion,extraTargets});\n"
    " if(target&&(Number(e.damage)>0||e.type==='heal'||e.type==='shield'||e.type==='ko')){\n"
    " const n=document.createElement('span');"
    "n.className='damage-float '+(e.type==='heal'?'heal':e.type==='shield'?'shield':profile.heavy?'crit':'');\n"
    " n.textContent=e.type==='ko'?'K.O.':Number(e.damage)>0?'−'+e.damage:e.type==='heal'?'Soin':'Bouclier';"
    "target.append(n);setTimeout(()=>n.remove(),Math.max(250,fxDelay50-40))}\n"
    "}\n"
    "function finishBattleUI"
)
if old_ab:
    # Avoid duplicating gearIndex50
    if "gearIndex50" in app:
        new_ab = new_ab.replace(
            "const gearIndex50=new Map(ALL.items.flatMap(g=>(g.effects||[]).map(e=>[e.key,g])));\n",
            "",
            1,
        )
    app = app[: old_ab.start()] + new_ab + app[old_ab.end() :]
    report.append("animateBattle replaced with V50 profile50/animate50")
else:
    report.append("WARN animateBattle not found")

# Ensure gearIndex50 once before animateBattle
if "const gearIndex50=" not in app:
    app = app.replace(
        "function animateBattle(e){",
        "const gearIndex50=new Map(ALL.items.flatMap(g=>(g.effects||[]).map(e=>[e.key,g])));\nfunction animateBattle(e){",
        1,
    )
    report.append("gearIndex50 added")

# ---- soundtrack50 in sceneCue ----
if "soundtrack50(" not in app:
    # Find sceneCue body music section in current
    m = re.search(r"function sceneCue\(force\)\{[\s\S]{0,1600}", app)
    print("sceneCue head:\n", (m.group(0) if m else "missing")[:1200])
    # Prefer replacing musicNodes clearing to also start soundtrack50
    if "for(const n of musicNodes)" in app or "musicNodes" in app:
        # Insert after computing audioScene
        # Look for pattern: if(!force && audioScene===scene)return
        m2 = re.search(
            r"if\(!force&&audioScene===scene\)return;audioScene=scene;[\s\S]{0,400}",
            app,
        )
        if not m2:
            m2 = re.search(r"audioScene=scene;[\s\S]{0,400}", app)
        print("audioScene assign:\n", (m2.group(0) if m2 else "missing")[:400])

# Patch sceneCue music using patch version's soundtrack approach (hybrid)
m_scene_pat = re.search(r"function sceneCue\(force\)\{[\s\S]*?\n(?=function |document\.|const |let |async )", pat)
m_scene_cur = re.search(r"function sceneCue\(force\)\{[\s\S]*?\n(?=function |document\.|const |let |async )", app)
if m_scene_pat and m_scene_cur:
    # Don't fully replace — graft soundtrack50 call
    # After audioScene=scene in current, stop old and start soundtrack50
    if "soundtrack50(" not in app:
        app = re.sub(
            r"(audioScene=scene;)",
            r"\1try{for(const n of musicNodes){try{n.stop?.();n.pause?.()}catch{}}musicNodes=[];"
            r"const st=soundtrack50(scene,R()?.act||0,{music:!!S.settings.music,ambience:!!S.settings.sound});"
            r"if(st)musicNodes.push(st);}catch{}",
            app,
            count=1,
        )
        report.append("soundtrack50 grafted into sceneCue")
else:
    report.append("WARN sceneCue graft skipped")

# resumeAudio listeners once
if app.count("resumeAudio50") < 2:
    if "document.addEventListener('pointerdown',resumeAudio50" not in app:
        app += "\ndocument.addEventListener('pointerdown',resumeAudio50,{capture:true});\n"
        app += "document.addEventListener('keydown',resumeAudio50,{capture:true});\n"
        report.append("resumeAudio50 listeners added")

# finishBattleUI should reset fxDelay50
if "fxDelay50=760" not in app:
    app = app.replace(
        "function finishBattleUI(){clearTimeout(timer);try{cancelFX();stopSfx50()}catch{};",
        "function finishBattleUI(){clearTimeout(timer);try{cancelFX();stopSfx50()}catch{};fxDelay50=760;",
        1,
    )
    report.append("finishBattleUI resets fxDelay50")

app_path.write_text(app, encoding="utf-8")
print("\n".join(report))
print("DONE")
