# -*- coding: utf-8 -*-
from pathlib import Path
import re
import subprocess

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
eng_path = G / "src/v40/engine.js"
app_path = G / "src/v40/app.js"
css_path = G / "src/v44/cards.css"
combat_css = G / "src/v50/combat.css"
idx = G / "index.html"
report = []

eng = eng_path.read_text(encoding="utf-8")
app = app_path.read_text(encoding="utf-8")

# --- resolveEvent: market browse → sell shop ---
old_re = re.search(r"export function resolveEvent\(r,choice\)\{[\s\S]*?\n(?=export function )", eng)
new_re = (
    "export function resolveEvent(r,choice){if(r.phase!=='event'||!r.event.choices.some(x=>x[0]===choice))return false;"
    "if(choice==='pay'&&r.coins<25)return false;"
    "if(choice==='browse'){r.phase='shop';r.stock=[];r.shopMode='sell';r.revision++;return true;}"
    "if(choice==='heal')heal(r,.25);"
    "if(choice==='coins')r.coins+=r.event?.id==='market'?30:45;"
    "if(choice==='train')for(const u of r.units)u[r.event.id==='recruit'?'speed':'attack']=Math.round(u[r.event.id==='recruit'?'speed':'attack']*1.05);"
    "if(choice==='pay'){r.coins-=25;heal(r,.5)}"
    "if(choice==='risk'){for(const u of r.units)u.hp=Math.max(1,Math.round(u.hp*.9));r.coins+=60}"
    "if(choice==='hero'){const o=rewardOffers(r,'hero')[0];if(o)r.units.push(unit(catalog(r.worlds).byId.get(o.id),o.finish||'black'))}"
    "if(choice==='gear'){const o=rewardOffers(r,'gear')[0];if(o)r.items.push({uid:uid(),cardId:o.id,finish:o.finish})}"
    "nextNode(r);return true;}\n"
)
if old_re:
    eng = eng[: old_re.start()] + new_re + eng[old_re.end() :]
    eng_path.write_text(eng, encoding="utf-8")
    report.append("resolveEvent market browse")
else:
    report.append("WARN resolveEvent missing")

# ========== APP ==========

# --- shop UI ---
old_shop = re.search(r"function shop\(\)\{[\s\S]*?\n(?=function |const )", app)
new_shop = r'''function shop(){const r=R(),c=E.catalog(r.worlds);const sellOnly=r.shopMode==='sell';
 const healTargets=r.units.filter(u=>u.hp>0);
 const sellUnits=r.units.length>1?r.units:[];
 return `${hud()}${heading(sellOnly?'Comptoir — vente':'Le marchand des horizons',sellOnly?'Échange tes cartes contre des zénis.':'1 allié, armes ou armures, une relique, un mystère. Soin 15 zénis = 25 % PV.')}
 ${sellOnly?'':`<div class="shop-grid">${r.stock.map(o=>{const cardObj=c.byId.get(o.id);return `<section class="panel shop-offer">${card(cardObj,{finish:o.finish||'black',hidden:!!o.hidden,inspect:!o.hidden})}<div class="shop-meta"><b>${o.hidden?'Carte mystère':esc(cardObj?.name||'')}</b><small>${o.type==='relic'?'Relique':o.type==='hero'?'Personnage':esc(cardObj?.category||'Équipement')}</small></div>${button(o.bought?'Acquis':icon('coin')+' '+o.cost,'buy',`data-token="${o.token}" ${o.bought||r.coins<o.cost?'disabled':''}`,'primary full')}</section>`}).join('')}</div>
 <div class="panel shop-heal-box"><h3>Soins du camp · 15 zénis · +25 % PV</h3><div class="shop-heal-row">${healTargets.map(u=>`<button class="button outline" data-action="shop-heal-unit" data-uid="${u.uid}" ${r.coins<15||u.hp>=u.maxHp?'disabled':''}>${esc(c.byId.get(u.cardId)?.name||'?')} (${u.hp}/${u.maxHp})</button>`).join('')||'<p class="empty">Aucun allié à soigner.</p>'}</div></div>`}
 <div class="panel shop-sell-box"><h3>Vendre des cartes</h3><p class="subtle">Uniquement chez le marchand (ou l’événement comptoir). Tu dois garder au moins 1 personnage.</p>
 <div class="shop-sell-grid">${sellUnits.map(u=>{const h=c.byId.get(u.cardId);const price=Math.max(8,12+E.RARITIES.indexOf(h.rarity7||h.rarity)*10+(u.finish==='gold'?12:u.finish==='white'?4:0));return `<div class="shop-sell-item">${card(h,{finish:u.finish||'black',inspect:false,compact:true})}${button('Vendre · '+price+'ẑ','sell-unit',`data-uid="${u.uid}"`,'outline full')}</div>`}).join('')}
 ${r.items.map(it=>{const g=c.byId.get(it.cardId);const price=Math.max(6,8+E.RARITIES.indexOf(g.rarity)*8+(it.finish==='gold'?10:0));return `<div class="shop-sell-item">${card(g,{finish:it.finish||'black',inspect:false,compact:true})}${button('Vendre · '+price+'ẑ','sell-item',`data-uid="${it.uid}"`,'outline full')}</div>`}).join('')}
 ${!sellUnits.length&&!r.items.length?'<p class="empty">Rien à vendre pour l’instant.</p>':''}</div></div>
 <div class="actions center">${button('Continuer la route','leave','','primary')}</div>`}
}
'''
if old_shop:
    app = app[: old_shop.start()] + new_shop + app[old_shop.end() :]
    report.append("shop UI rebuild")
else:
    report.append("WARN shop fn missing")

# --- treasure UI ---
if "function treasure(" not in app:
    treasure_ui = r'''function treasure(){const r=R(),c=E.catalog(r.worlds);return `${hud()}${heading('Coffre du chemin','Choisis l’une des deux faveurs du destin — heal, relique, mystère, boost…')}<div class="reward-options treasure-options">${(r.rewards||[]).map(o=>`<section class="reward-option panel">${o.id?card(c.byId.get(o.id),{finish:o.finish||'black',hidden:!!o.hidden,inspect:!o.hidden}):`<div class="boon-art">${icon(o.type==='heal'?'heart':o.type==='relic'?'star':o.type==='boost'?'trophy':'coin')}<h2>${esc(o.label||o.type)}</h2><p>${esc(o.text||'')}</p></div>`}${button(o.hidden?'Tenter le destin':'Choisir','treasure-pick',`data-token="${o.token}"`,'primary full')}</section>`).join('')}</div>`}
'''
    # insert before rewards or shop
    m = re.search(r"function rewards\(", app)
    if m:
        app = app[: m.start()] + treasure_ui + app[m.start() :]
        report.append("treasure() UI")
    else:
        report.append("WARN treasure UI insert fail")

# wire run() phases
app = app.replace(
    "return ({draft,map,prepare,reward:rewards,shop,event,rest,chapter,end,combat:()=>combat()})[r.phase]?.()||setup()}",
    "return ({draft,map,prepare,reward:rewards,treasure,shop,event,rest,chapter,end,combat:()=>combat()})[r.phase]?.()||setup()}",
    1,
)
report.append("run() treasure phase")

# --- inventory gear labels ---
old_inv_gear = "${['weapon','armor'].map(slot=>{const it=r.items.find(g=>g.uid===u[slot]);return it?`<button data-action=\"unequip\" data-uid=\"${it.uid}\">${icon(slot==='weapon'?'sword':'shield')}${esc(c.byId.get(it.cardId)?.name)} ×</button>`:`<span>${slot==='weapon'?'Arme / outil':'Armure'} libre</span>`}).join('')}"
new_inv_gear = "${['weapon','armor'].map((slot,si)=>{const it=r.items.find(g=>g.uid===u[slot]);const g=it&&c.byId.get(it.cardId);const cat=g?(g.category==='arme'?'Arme':g.category==='armure'?'Armure':g.category==='outil'?'Outil':'Objet'):'';return it?`<button data-action=\"unequip\" data-uid=\"${it.uid}\">${icon(g?.category==='armure'?'shield':g?.category==='outil'?'star':'sword')}${esc(cat)} · ${esc(g?.name)} ×</button>`:`<span>Emplacement ${si+1} libre (arme / armure / outil)</span>`}).join('')}"
if old_inv_gear in app:
    app = app.replace(old_inv_gear, new_inv_gear, 1)
    report.append("inventory dual gear labels")
else:
    # looser
    if "Arme / outil" in app:
        app = app.replace(
            "`<span>${slot==='weapon'?'Arme / outil':'Armure'} libre</span>`",
            "`<span>Emplacement libre (arme / armure / outil)</span>`",
            1,
        )
        report.append("inventory free slot label softened")
    else:
        report.append("WARN inventory gear pattern miss")

# --- atelier gallery with real examples ---
old_atelier = re.search(r"function atelier\(\)\{[\s\S]*?\n(?=function |const |let )", app)
new_atelier = r'''function atelier(){const cat=E.catalog([S.world]);
 const pick=(rarity)=>{const list=cat.heroes.filter(h=>(h.rarity7||h.rarity)===rarity&&h.portrait&&!String(h.portrait).includes('missing'));return list[Math.floor(list.length*0.35)]||list[0]||cat.heroes.find(h=>h.portrait)||cat.heroes[0]};
 const samples=E.RARITIES.map(r=>pick(r)).filter(Boolean);
 const finishes=['black','white','gold'];
 const gearCats=[['arme','Armes'],['armure','Armures'],['outil','Outils'],['consommable','Consommables']];
 const gearSamples=gearCats.map(([k,label])=>{const g=cat.items.find(x=>x.category===k&&x.portrait)||cat.items.find(x=>x.category===k);return g?{g,label}:null}).filter(Boolean);
 const mystHero=pick('rare')||samples[2]||samples[0];
 return `${brand()}${heading('Galerie des templates','Un vrai exemplaire par rareté et finition — plus de cartes grisées.',true)}
 <div class="actions dual-cta">${button('Retour collection','page','data-page="collection"','primary play-xl play-alt')}</div>
 <div class="design-gallery">
 <h2>7 raretés · 3 finitions</h2>
 <div class="atelier-grid">${samples.flatMap(h=>finishes.map(f=>`<button class="design-tile panel" data-action="inspect" data-id="${esc(h.id)}" data-finish="${f}"><span class="eyebrow">${E.LABELS[h.rarity7||h.rarity]} · ${f==='white'?'Blanche':f==='gold'?'Dorée':'Noire'}</span>${card(h,{finish:f,inspect:false})}</button>`)).join('')}</div>
 <h2>Carte mystère (modèle V45)</h2>
 <div class="atelier-grid"><div class="design-tile panel">${card(mystHero,{finish:'black',hidden:true,inspect:false})}<span class="eyebrow">Proposition mystère</span></div></div>
 <h2>Équipements réels</h2>
 <div class="atelier-grid gear-gallery">${gearSamples.flatMap(({g,label})=>finishes.map(f=>`<button class="design-tile panel" data-action="inspect" data-id="${esc(g.id)}" data-finish="${f}"><span class="eyebrow">${esc(label)} · ${f==='gold'?'Dorée':f==='white'?'Blanche':'Noire'}</span>${card(g,{finish:f,inspect:false})}</button>`)).join('')}</div>
 <h2>Galerie des effets de combat</h2>
 <p class="atelier-fx-note">Chaque famille est branchée aux sons et aux visuels V50.</p>
 <div class="atelier-grid fx-gallery">${[['punch','Frappe'],['slash','Tranchant'],['beam','Rayon'],['multi','Rafale'],['blast','Explosion'],['critical','Critique'],['counter','Riposte'],['heal','Soin'],['shield','Bouclier'],['dot','DoT'],['control','Contrôle'],['buff','Boost'],['aura','Aura / Ultimate'],['ko','K.O.'],['revive','Résurrection']].map(([fam,label])=>`<button class="design-tile panel fx-tile" data-action="preview-fx" data-fx="${fam}"><span class="eyebrow">FX · ${label}</span><span class="fx-swatch fx-${fam}"></span><b>${label}</b><small>Son + visuel</small></button>`).join('')}</div>
 </div>`}
'''
if old_atelier:
    app = app[: old_atelier.start()] + new_atelier + app[old_atelier.end() :]
    report.append("atelier real template gallery")
else:
    report.append("WARN atelier missing")

# --- click handlers: shop-heal-unit, sell, treasure-pick; fix shop-heal ---
# Replace shop-heal handler
old_heal_h = "if(a==='shop-heal'){perform(()=>{if(R().phase!=='shop'||R().coins<25)return false;R().coins-=25;E.heal(R(),.5);return true});return}"
new_heal_h = (
    "if(a==='shop-heal-unit'){const uid=el.dataset.uid;perform(()=>{const r=R();if(r.phase!=='shop'||r.coins<15)return false;"
    "const u=r.units.find(x=>x.uid===uid);if(!u||u.hp<=0||u.hp>=u.maxHp)return false;"
    "r.coins-=15;u.hp=Math.min(u.maxHp,u.hp+Math.round(u.maxHp*.25));r.revision++;return true});cue('heal');return}"
    "if(a==='sell-unit'){const res=E.sell(R(),{kind:'unit',uid:el.dataset.uid});if(res){toast('Vendu : '+res.name+' · +'+res.price+'ẑ');cue('click');render()}return}"
    "if(a==='sell-item'){const res=E.sell(R(),{kind:'item',uid:el.dataset.uid});if(res){toast('Vendu : '+res.name+' · +'+res.price+'ẑ');cue('click');render()}return}"
    "if(a==='treasure-pick'){const r=R(),o=(r.rewards||[]).find(x=>x.token===el.dataset.token),h=o?.id?E.catalog(r.worlds).byId.get(o.id):null;"
    "if(perform(()=>E.chooseTreasure(r,o.token))&&h)showReveal(h,o.finish||'black',o.hidden?'MYSTÈRE RÉVÉLÉ':'TRÉSOR');else if(!h)cue('heal');return}"
)
if old_heal_h in app:
    app = app.replace(old_heal_h, new_heal_h, 1)
    report.append("handlers heal/sell/treasure")
else:
    # insert before leave handler
    if "if(a==='leave')" in app and "shop-heal-unit" not in app:
        app = app.replace("if(a==='leave')", new_heal_h + "if(a==='leave')", 1)
        report.append("handlers inserted before leave")
    else:
        report.append("WARN heal handler pattern miss")

# leave should clear shopMode
if "if(a==='leave'){perform(()=>E.nextNode(R()));return}" in app:
    app = app.replace(
        "if(a==='leave'){perform(()=>E.nextNode(R()));return}",
        "if(a==='leave'){perform(()=>{const r=R();r.shopMode=null;return E.nextNode(r)});return}",
        1,
    )
    report.append("leave clears shopMode")

# buy reveal for relic/hidden
# existing buy handler OK if showReveal works with relic cards

# --- KO: delay vanish, stamp 1s ---
# paintBattle already adds stamp; improve timing via CSS. Also ensure ko-out after delay in JS:
old_ko = (
    "if(!f.alive){el.classList.add('ko-out');if(!el.querySelector('.ko-stamp')){"
    "const stamp=document.createElement('span');stamp.className='ko-stamp';stamp.setAttribute('aria-hidden','true');"
    "stamp.textContent='K.O.';el.append(stamp)}}else{el.classList.remove('ko-out');el.querySelector('.ko-stamp')?.remove()}"
)
new_ko = (
    "if(!f.alive){if(!el.querySelector('.ko-stamp')){const stamp=document.createElement('span');"
    "stamp.className='ko-stamp';stamp.setAttribute('aria-hidden','true');stamp.textContent='K.O.';el.append(stamp)}"
    "el.classList.add('ko-hold');"
    "if(!el.dataset.koTimer){el.dataset.koTimer='1';setTimeout(()=>{el.classList.add('ko-out');},1000)}}"
    "else{el.classList.remove('ko-out','ko-hold');delete el.dataset.koTimer;el.querySelector('.ko-stamp')?.remove()}"
)
if old_ko in app:
    app = app.replace(old_ko, new_ko, 1)
    report.append("KO hold 1s before vanish")
else:
    report.append("WARN KO paintBattle pattern miss")

app_path.write_text(app, encoding="utf-8")
report.append("app written")

# ========== CSS ==========
css = css_path.read_text(encoding="utf-8")
ko_block = r'''
/* === KO template hold 1s then vanish === */
.fighter .ko-stamp{
  position:absolute;left:50%;top:42%;z-index:40!important;pointer-events:none;
  translate:-50% -50%;
  font:800 clamp(28px,5cqw,48px)/1 "Arena Display",Impact,sans-serif;letter-spacing:.06em;
  color:#fff4d6;padding:8px 18px;
  border-top:4px solid #f0e0c0;border-bottom:4px solid #f0e0c0;
  background:linear-gradient(180deg,#8a3034ee,#5a181cee);
  box-shadow:0 4px 0 #1a2430,0 10px 28px #000c,0 0 20px #ff5a5a55;
  text-shadow:0 3px #2a1820;opacity:0;transform:scale(.55) rotate(-18deg);
}
.fighter.fallen .ko-stamp,
.fighter.ko-hold .ko-stamp,
.fighter.ko-out .ko-stamp,
.fighter.fx50-dying .ko-stamp{
  animation:koStamp47 .5s cubic-bezier(.2,.85,.3,1) forwards;
  opacity:1;
}
.fighter.fallen .cin47,
.fighter.ko-hold .cin47,
.fighter.ko-out .cin47,
.fighter.fx50-dying .cin47{
  filter:grayscale(1) brightness(.42)!important;
  transition:filter .35s ease;
}
.fighter.ko-hold{opacity:1!important}
.fighter.fallen.ko-out,
.fighter.ko-out{
  animation:koVanish47 .85s ease forwards;
}
@keyframes koStamp47{
  0%{opacity:0;transform:scale(.5) rotate(-26deg)}
  60%{opacity:1;transform:scale(1.1) rotate(-12deg)}
  100%{opacity:1;transform:scale(1) rotate(-14deg)}
}
@keyframes koVanish47{
  0%{opacity:1;transform:none}
  100%{opacity:0;transform:translateY(24px) scale(.84);filter:grayscale(1) brightness(.2);pointer-events:none}
}
'''
# Replace old KO block if present
if "/* === punchlist: KO" in css:
    start = css.find("/* === punchlist: KO")
    # find next major section FX gallery
    end = css.find("/* FX gallery", start)
    if end < 0:
        end = start + 800
    css = css[:start] + ko_block + "\n" + css[end:]
    report.append("KO CSS replaced")
else:
    css = css.rstrip() + "\n" + ko_block + "\n"
    report.append("KO CSS appended")

# shop/treasure/atelier helpers
extra = r'''
/* shop / treasure / atelier */
.shop-heal-box,.shop-sell-box{margin:16px 0;padding:14px}
.shop-heal-row,.shop-sell-grid{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px}
.shop-sell-item{width:min(140px,46%);display:flex;flex-direction:column;gap:6px}
.shop-meta{text-align:center;margin:6px 0}
.treasure-options{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
@media(max-width:720px){.treasure-options{grid-template-columns:1fr}.shop-sell-item{width:100%}}
.design-gallery .atelier-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px}
.design-tile .v44-card-shell,.design-tile .cin47{width:100%!important;max-width:200px;margin:0 auto;aspect-ratio:2/3;height:auto!important;min-height:180px;position:relative}
.design-tile .cin47{position:absolute!important;inset:0!important;height:100%!important}
'''
if "/* shop / treasure / atelier */" not in css:
    css += "\n" + extra + "\n"
    report.append("shop/treasure/atelier CSS")
css_path.write_text(css, encoding="utf-8")

# soften v50 dying override so KO stamp wins
if combat_css.exists():
    cc = combat_css.read_text(encoding="utf-8")
    if "ko-stamp" not in cc:
        cc += "\n.fighter .ko-stamp{z-index:50!important}.fighter.fx50-dying .ko-stamp{opacity:1!important;animation:koStamp47 .5s forwards!important}\n"
        combat_css.write_text(cc, encoding="utf-8")
        report.append("v50 combat.css KO stamp priority")

# cache bust
html = idx.read_text(encoding="utf-8")
html2 = re.sub(r"\?v=[^\"'&\s]+", "?v=shop1", html)
if html2 == html:
    html2 = html.replace("v50a", "shop1")
idx.write_text(html2, encoding="utf-8")
report.append("cache shop1")

# syntax check
r = subprocess.run(["node", "--check", str(app_path)], capture_output=True, text=True)
report.append("app syntax " + ("OK" if r.returncode == 0 else r.stderr[:500]))
r2 = subprocess.run(["node", "--check", str(eng_path)], capture_output=True, text=True)
report.append("eng syntax " + ("OK" if r2.returncode == 0 else r2.stderr[:500]))

print("\n".join(report))
