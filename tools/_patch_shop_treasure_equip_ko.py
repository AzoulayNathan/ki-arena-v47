# -*- coding: utf-8 -*-
"""Shop/treasure/equip/KO/atelier fixes."""
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
eng_path = G / "src/v40/engine.js"
app_path = G / "src/v40/app.js"
css_path = G / "src/v44/cards.css"
royal_path = G / "src/v48/royal.css"
idx_path = G / "index.html"
report = []

eng = eng_path.read_text(encoding="utf-8")
app = app_path.read_text(encoding="utf-8")

# ========== ENGINE ==========

# --- makeStock: 1 hero, armes/armures, 1 relic, 1 mystery ---
old_stock = re.search(r"export function makeStock\(r\)\{[\s\S]*?\n(?=export function )", eng)
new_stock = r'''export function makeStock(r){const c=catalog(r.worlds);
 const heroPool=c.heroes.filter(h=>h.percentile>.16&&h.percentile<Math.min(.95,.48+r.act*.12));
 const hero=unique(r,heroPool,1)[0];
 const gearPool=c.items.filter(g=>['arme','armure'].includes(g.category)&&RARITIES.indexOf(g.rarity)<=Math.min(6,2+r.act));
 const gear=unique(r,gearPool.length?gearPool:c.items.filter(g=>g.category!=='consommable'),2);
 const relicPool=c.relics.filter(x=>!r.relics.includes(x.id)&&x.tier<=Math.min(4,1+r.act));
 const relic=take(r,relicPool.length?relicPool:c.relics);
 const mystPool=c.heroes.filter(h=>h.percentile>.2&&h.percentile<.7&&(!hero||h.person!==hero.person));
 const mystery=unique(r,mystPool.length?mystPool:c.heroes,1)[0];
 const out=[];
 if(hero)out.push({id:hero.id,type:'hero',cost:50+Math.round(hero.percentile*75),finish:'black',hidden:false});
 for(const g of gear)out.push({id:g.id,type:'gear',cost:22+RARITIES.indexOf(g.rarity)*14,finish:random(r)<.12?'gold':random(r)<.45?'white':'black',hidden:false});
 if(relic)out.push({id:relic.id,type:'relic',cost:40+10*r.act+(relic.tier||1)*8,finish:'black',hidden:false});
 if(mystery)out.push({id:mystery.id,type:'hero',cost:60+Math.round(mystery.percentile*80),finish:random(r)<.15?'gold':'black',hidden:true});
 return out.map(o=>({...o,token:uid(),bought:false}));
}
'''
if old_stock:
    eng = eng[: old_stock.start()] + new_stock + eng[old_stock.end() :]
    report.append("makeStock rebuilt")
else:
    report.append("WARN makeStock missing")

# --- buy: support relic ---
old_buy = re.search(r"export function buy\(r,token\)\{[\s\S]*?\n(?=export function )", eng)
new_buy = r'''export function buy(r,token){if(r.phase!=='shop')return false;const o=r.stock.find(x=>x.token===token);if(!o||o.bought||r.coins<o.cost)return false;const c=catalog(r.worlds);const card=c.byId.get(o.id);if(!card)return false;if(o.type==='hero'&&r.units.some(u=>u.person===card.person))return false;r.coins-=o.cost;o.bought=true;if(o.type==='hero')r.units.push(unit(card,o.finish||'black'));else if(o.type==='relic'){r.relics.push(o.id);if(r.activeRelics.length<3)r.activeRelics.push(o.id)}else r.items.push({uid:uid(),cardId:o.id,finish:o.finish||'black'});r.revision++;return true;}
'''
if old_buy:
    eng = eng[: old_buy.start()] + new_buy + eng[old_buy.end() :]
    report.append("buy supports relic")

# --- sell ---
if "export function sell(" not in eng:
    sell_fn = r'''export function sell(r,{kind,uid:id,cardId}={}){if(r.phase!=='shop'&&!(r.phase==='event'&&r.event?.id==='market'))return false;const c=catalog(r.worlds);if(kind==='unit'){if(r.units.length<=1)return false;const i=r.units.findIndex(u=>u.uid===id);if(i<0)return false;const u=r.units[i],h=c.byId.get(u.cardId);const price=Math.max(8,12+RARITIES.indexOf(h.rarity7||h.rarity)*10+(u.finish==='gold'?12:u.finish==='white'?4:0));for(const slot of ['weapon','armor']){if(u[slot]){const it=r.items.find(x=>x.uid===u[slot]);if(it){/* keep item in bag */}u[slot]=null}}r.units.splice(i,1);r.coins+=price;r.revision++;return {price,name:h.name}}if(kind==='item'){const i=r.items.findIndex(x=>x.uid===id);if(i<0)return false;const it=r.items[i],g=c.byId.get(it.cardId);for(const u of r.units)for(const slot of ['weapon','armor'])if(u[slot]===id)u[slot]=null;const price=Math.max(6,8+RARITIES.indexOf(g.rarity)*8+(it.finish==='gold'?10:0));r.items.splice(i,1);r.coins+=price;r.revision++;return {price,name:g.name}}return false;}
'''
    # insert before unequip or after buy
    m = re.search(r"export function unequip\(", eng)
    if m:
        eng = eng[: m.start()] + sell_fn + eng[m.start() :]
        report.append("sell() added")
    else:
        report.append("WARN sell insert failed")

# --- treasure offers + enterNode treasure ---
old_enter = "else if(n.kind==='treasure'){r.coins+=35+10*r.act;r.rewards=rewardOffers(r,'relic');r.rewardStage=2;r.phase='reward'}"
new_enter = "else if(n.kind==='treasure'){r.phase='treasure';r.rewards=treasureOffers(r);r.rewardStage=0}"
if old_enter in eng:
    eng = eng.replace(old_enter, new_enter, 1)
    report.append("treasure node → 2 random choices")
else:
    report.append("WARN treasure enterNode pattern miss")

treasure_fn = r'''export function treasureOffers(r){const c=catalog(r.worlds);const bag=[];
 bag.push({type:'heal',amount:.25,label:'Souffle de vie',text:'Rend 25 % des PV max aux survivants.'});
 bag.push({type:'coins',amount:35+12*r.act,label:'Coffre de zénis',text:'+'+(35+12*r.act)+' zénis.'});
 bag.push({type:'boost',amount:.08,label:'Bénédiction martiale',text:'ATQ et PV max +8 % pour l’équipe.'});
 const relicPool=c.relics.filter(x=>!r.relics.includes(x.id)&&x.tier<=Math.min(4,1+r.act));
 const relic=take(r,relicPool.length?relicPool:c.relics.filter(x=>!r.relics.includes(x.id)));
 if(relic)bag.push({type:'relic',id:relic.id,label:relic.name,text:relic.text||'Une relique pour la suite.'});
 const gearPool=c.items.filter(x=>x.category!=='consommable'&&RARITIES.indexOf(x.rarity)<=Math.min(6,2+r.act));
 const gear=unique(r,gearPool,1)[0];
 if(gear)bag.push({type:'gear',id:gear.id,finish:random(r)<.15?'gold':random(r)<.5?'white':'black',hidden:true,label:'Butin mystère',text:'Un équipement caché se révèle au choix.'});
 const seen=new Set(r.units.map(u=>u.person));
 const heroPool=c.heroes.filter(h=>!seen.has(h.person)&&h.percentile>.18&&h.percentile<.55);
 const hero=unique(r,heroPool.length?heroPool:c.heroes.filter(h=>!seen.has(h.person)),1)[0];
 if(hero)bag.push({type:'hero',id:hero.id,finish:'black',hidden:true,label:'Allié mystère',text:'Un visage voilé rejoint ta cause.'});
 // pick 2 distinct
 const picks=[];
 const pool=[...bag];
 while(picks.length<2&&pool.length){const i=Math.floor(random(r)*pool.length);picks.push(pool.splice(i,1)[0])}
 return picks.map(o=>({...o,token:uid()}));
}
export function chooseTreasure(r,token){if(r.phase!=='treasure')return false;const o=r.rewards.find(x=>x.token===token);if(!o)return false;const c=catalog(r.worlds);if(o.type==='hero')r.units.push(unit(c.byId.get(o.id),o.finish||'black'));if(o.type==='gear')r.items.push({uid:uid(),cardId:o.id,finish:o.finish||'black'});if(o.type==='relic'){r.relics.push(o.id);if(r.activeRelics.length<3)r.activeRelics.push(o.id)}if(o.type==='heal')heal(r,o.amount||.25);if(o.type==='coins')r.coins+=o.amount||40;if(o.type==='boost'){const m=1+(o.amount||.08);for(const u of r.units){u.attack=Math.round(u.attack*m);u.maxHp=Math.round(u.maxHp*m);u.hp=Math.min(u.maxHp,Math.round(u.hp*m));u.speed=Math.max(1,Math.round(u.speed*(1+(o.amount||.08)*.5)))}}r.lastReward=o;r.revision++;nextNode(r);return true;}
'''
if "export function treasureOffers" not in eng:
    # insert before rewardOffers
    m = re.search(r"export function rewardOffers\(", eng)
    if m:
        eng = eng[: m.start()] + treasure_fn + eng[m.start() :]
        report.append("treasureOffers + chooseTreasure")
    else:
        report.append("WARN treasureOffers insert fail")

# --- equip: 2 slots, arme/armure/outil combinations ---
old_equip = re.search(r"export function equip\(r,itemId,unitId\)\{[\s\S]*?\n(?=export function )", eng)
new_equip = r'''export function gearCat(g){if(!g)return null;if(g.category==='arme')return 'arme';if(g.category==='armure')return 'armure';if(g.category==='outil')return 'outil';return null;}
export function equip(r,itemId,unitId){if(!['prepare','map','shop','rest','event','treasure','reward'].includes(r.phase))return false;const e=r.items.find(x=>x.uid===itemId),u=r.units.find(x=>x.uid===unitId),c=catalog(r.worlds);if(!e||!u)return false;const g=c.byId.get(e.cardId);if(g.universe!==c.byId.get(u.cardId).universe)return false;if(g.category==='consommable'){u.hp=Math.min(u.maxHp,u.hp+Math.round(u.maxHp*Math.max(.2,(g.heal||25)/100)));r.items=r.items.filter(x=>x.uid!==itemId);r.revision++;return true;}
 const cat=gearCat(g);if(!cat)return false;
 const slots=['weapon','armor'];
 const occ=slots.map(s=>{const it=r.items.find(x=>x.uid===u[s]);return {slot:s,uid:u[s],cat:it?gearCat(c.byId.get(it.cardId)):null}});
 // same category already on → replace that slot
 const same=occ.find(o=>o.cat===cat);
 let slot=null;
 if(same)slot=same.slot;
 else{const empty=occ.find(o=>!o.uid);if(empty)slot=empty.slot;else return false;} // both full with other cats
 // clear this item from other units/slots
 for(const v of r.units)for(const s of slots)if(v[s]===itemId)v[s]=null;
 u[slot]=itemId;r.revision++;return true;}
'''
if old_equip:
    eng = eng[: old_equip.start()] + new_equip + eng[old_equip.end() :]
    report.append("equip dual slots arme/armure/outil")

# equippedCard already uses weapon+armor items - OK for any category in those slots

# --- market event ---
old_events = "const EVENTS=[{"
if "id:'market'" not in eng and old_events in eng:
    market = "{id:'market',name:'Le comptoir ambulant',text:'Un marchand de passage rachète tes cartes en trop — personnages ou équipements.',choices:[['browse','Ouvrir le comptoir','Vendre des cartes contre des zénis.'],['coins','Marchander un pourboire','Gagne 30 zénis.']]},"
    eng = eng.replace(old_events, old_events + market, 1)
    report.append("market event added")

# resolveEvent market browse → stay in event with sell flag, or switch to shop-like
# Find resolveEvent / chooseEvent
m = re.search(r"if\(choice==='hero'\)\{[\s\S]{0,400}", eng)
# Find event choice handler
m = re.search(r"export function (resolveEvent|chooseEvent|eventChoice)\(", eng)
print("event fn:", m.group(0) if m else "searching...")
# grep event choice in eng
m = re.search(r"function \w+\(r,choice\)\{[\s\S]{0,900}choice==='heal'", eng)
if not m:
    m = re.search(r"if\(choice==='heal'\)heal[\s\S]{0,800}", eng)
print("event choice block found", bool(m))
if m:
    block = m.group(0)
    if "choice==='browse'" not in eng:
        # insert after pay risk etc - find the function containing choices
        pass

# Find full event resolver
em = re.search(r"export function \w+\(r,choice\)\{if\(!\['event'[\s\S]*?\n(?=export function )", eng)
if not em:
    em = re.search(r"export function eventPick\(r,choice\)\{[\s\S]*?\n(?=export function )", eng)
if not em:
    # try common name
    for name in ["pickEvent", "chooseEvent", "resolveEvent", "doEvent"]:
        em = re.search(rf"export function {name}\([\s\S]*?\n(?=export function )", eng)
        if em:
            print("found", name)
            break
if em:
    print("EVENT RESOLVER:\n", em.group(0)[:900])
else:
    # search choice==='pay'
    i = eng.find("choice==='pay'")
    print("pay at", i, eng[i - 200 : i + 500] if i > 0 else "")

eng_path.write_text(eng, encoding="utf-8")
print("engine partial written")
print("\n".join(report))
