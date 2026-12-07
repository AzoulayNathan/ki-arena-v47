import {finishMultiplier,gearMultiplier} from '../v51/editions.js';
import {DRAFT_BANDS} from '../arena/rules.js';
import {distributeExact} from '../survival/encounter.js';
import {seedState} from '../survival/random.js';
import {APPROVED_ART} from '../v44/approved-art.js';
import {RECOVERED_ART} from '../v47/recovered-art.js';
import {tryEvolveUnit} from '../v22/evolutions.js';
import {registry25,WORLDS25,RARITIES7} from '../v25/catalog.js';
import {RELICS25} from '../v25/relics.js';
import {relicEffects} from '../v22/relics.js';
import {runArenaBattle,seededRandom} from '../v22/battle.js';
import {PORTRAITS40} from './portraits.js';
import {OBJECT_ART} from '../v43/object-art.js';
import {artRecord43} from './art.js';
export const VERSION=40, WORLDS=['DB','ONEPIECE','NARUTO','HXH','JOJO','BERSERK'], RARITIES=RARITIES7;
export const LABELS={common:'Commune',uncommon:'Peu commune',rare:'Rare',super_rare:'Super rare',epic:'Épique',legendary:'Légendaire',divine:'Divine'};
export const NAMES={DB:'Dragon Ball',ONEPIECE:'One Piece',NARUTO:'Naruto',HXH:'Hunter × Hunter',JOJO:'JoJo',BERSERK:'Berserk'};
export const CHAPTERS=['Les vallées éveillées','Le désert des serments','Les îles suspendues','Le monde des deux lunes','La citadelle céleste','Les ruines de l’orage'];
export const MODES=[['solo','Aventure solo','Une équipe. Six mondes. Ta légende.','solo'],['draft','Draft Budget','Compose cinq cartes avec 100 KI.','solo'],['auto5','Duel libre','Choisis ton équipe et ton adversaire.','solo'],['tournament','Arena Cup','Trois manches vers le trophée.','solo'],['auction','Enchères','Deux à quatre joueurs autour des cartes.','multi'],['cup','Coupe multijoueur','Composez vos équipes. Un seul champion.','multi'],['keep','Garder ou tenter','Garde ton héros ou tente le prochain.','multi'],['preferences','Préférences','Deux personnages. Vos choix.','multi'],['duel','Power Duel','Reconnais la puissance des combattants.','arcade'],['rank','Blind Rank','Cinq cartes, cinq places sans retour.','arcade'],['pairs','Paires du destin','Retrouve les six paires.','arcade'],['intruder','Un visage de trop','Mémorise cinq visages et démasque l’intrus.','arcade'],['relay','Relais des signes','Observe. Mémorise. Rejoue la séquence.','arcade']];
const db=registry25(WORLDS);const cache=new Map();
const ROLE_HINTS={
  tank:['ward','cover','bastion','retaliate'],
  support:['mend','aid','purify','rally'],
  striker:['echo','pierce','leech','mark'],
  speed:['haste','echo','mark','slow'],
  control:['weaken','silence','slow','mark'],
  tactic:['cover','rally','mark','pierce']
};
const OP_INFO={
  ward:['Garde lunaire','Bouclier de 14 % des PV max au départ.','opening','guard'],
  cover:['Protection tactique','Bouclier de 14 % des PV max à l’allié le plus fragile.','opening','bridge'],
  bastion:['Front uni','Toute l’équipe gagne un léger bouclier au départ.','opening','guard'],
  retaliate:['Riposte prête','Après avoir subi un coup, renvoie des dégâts une fois.','pressure','slash'],
  mend:['Second souffle','Au round 2, récupère une partie de ses PV max.','rhythm','restore'],
  aid:['Renfort vital','Soigne l’allié le plus blessé une fois.','opening','aid'],
  purify:['Clarté','Nettoie un malus et stabilise un allié.','resolve','purify'],
  rally:['Élan partagé','Renforce l’attaque d’un allié clé.','opening','flare'],
  echo:['Frappe vive','Déclenche un second impact léger après son action.','assault','lance'],
  pierce:['Brèche','La prochaine attaque traverse une partie du bouclier.','assault','reticle'],
  leech:['Ponction','Récupère des PV après un coup réussi.','assault','siphon'],
  mark:['Cible marquée','Prépare la prochaine cible prioritaire.','opening','reticle'],
  weaken:['Pression','Affaiblit un adversaire pendant 2 rounds.','assault','bind'],
  silence:['Verrou','Suspend la prochaine capacité adverse.','opening','sigil'],
  slow:['Frein','Réduit la vitesse adverse pendant 2 rounds.','assault','orbit'],
  haste:['Accélération','Gagne de la vitesse pendant 2 rounds.','opening','dash']
};
function minor(h){
  const role=String(h.strategyRole||'').toLowerCase();
  const name=String(h.name||'').toLowerCase();
  const stats={atk:h.attack||0,hp:h.maxHp||0,speed:h.speed||0};
  const seed=[...String(h.person||h.id)].reduce((n,c)=>n+c.charCodeAt(0),0)+(h.rank||0);
  const seededBuckets=['tactic','speed','striker','control','tank','support'];
  let bucket=seededBuckets[seed%seededBuckets.length];
  if(stats.speed>=130&&stats.speed>=stats.atk*.85)bucket='speed';
  else if(stats.atk>=250&&stats.atk>=stats.speed*1.45)bucket='striker';
  else if(stats.hp>=720&&stats.hp>=stats.atk*2.6)bucket='tank';
  else if(/support|soin|soutien|médec|medic/.test(role))bucket='support';
  else if(/contr|magi|myst|tech|strat/.test(role))bucket='control';
  const iconicSupport=/bulma|komugi|leorio|sakura|chopper|farnese|schierke|tonio|josuke/.test(name);
  const iconicCarry=/goku|vegeta|luffy|gon|guts|jotaro|naruto|killua|zoro|sasuke/.test(name);
  const iconicControl=/dio|madara|itachi|hisoka|griffith|meruem|crocodile|cell|frieza/.test(name);
  if(iconicSupport)bucket='support';
  else if(iconicCarry)bucket='striker';
  else if(iconicControl)bucket='control';
  let pool=ROLE_HINTS[bucket]||ROLE_HINTS.tactic;
  if(iconicSupport)pool=['mend','aid','purify','rally'];
  else if(iconicCarry)pool=['echo','pierce','haste','leech'];
  else if(iconicControl)pool=['weaken','silence','slow','mark'];
  const op=pool[seed%pool.length];
  const info=OP_INFO[op]||OP_INFO.echo;
  return [{key:h.id+':v40:talent',type:'tactic24',op,name:info[0],description:info[1],trigger:info[2],strength:.9,limit:1,visual:info[3],origin:'V40_MINOR',editorialRole:bucket}];
}



const GEAR_BOOSTS={
  arme:{atk:[4,6,8,10,13,16,20],hp:[0,0,0,0,2,3,5],speed:[0,0,1,1,2,3,4]},
  armure:{atk:[0,0,0,1,1,2,3],hp:[6,8,11,14,18,22,28],speed:[0,0,0,0,1,1,2]},
  outil:{atk:[0,1,2,3,4,5,6],hp:[2,3,4,5,7,9,11],speed:[1,2,3,4,5,6,8]},
  consommable:{atk:[0,0,0,0,0,0,0],hp:[0,0,0,0,0,0,0],speed:[0,0,0,0,0,0,0]}
};
const GEAR_KEYWORDS={
  speed:/(?:rapid|vitesse|speed|eclair|flash|leger|l[ée]ger|agile|faucon|wing|aile|soru|shunpo|zoom|rocket|godspeed|kanmuru|sonic|swift)/i,
  hp:/(?:armure|bouclier|casque|plastron|gantelet|gant|cape|manteau|tunique|cuirasse|barriere|coeur|coeur|talisman|amulette|bracelet|bandage|baume|soin|senzu|graine|ration|medkit|veste)/i,
  atk:/(?:epee|épée|katana|sabre|lame|hache|marteau|masse|canon|fusil|pistolet|revolver|blaster|arc|arbalete|arbalète|lance|dague|couteau|griff|claw|gun|rifle|sniper|yoroi|hallebarde)/i
};
const BOOST_EFFECT_WEIGHTS={
  echo:{atk:3,speed:1},pierce:{atk:3},shatter:{atk:2},barrage:{atk:2,speed:1},bleed:{atk:2},sever:{atk:2},retaliate:{atk:1,hp:1},mark:{atk:1,speed:2},haste:{speed:3},ward:{hp:3},cover:{hp:2},mend:{hp:2},aid:{hp:1},weaken:{speed:1},slow:{speed:1},silence:{speed:1},leech:{atk:1,hp:1},stun:{atk:1,speed:1}
};
function rarityIndex(r){return Math.max(0,RARITIES.indexOf(r?.rarity7||r?.rarity||'common'));}
export function gearBaseBoosts(g){
  const idx=rarityIndex(g),cat=GEAR_BOOSTS[g.category]||GEAR_BOOSTS.outil,base={atk:cat.atk[idx]||0,hp:cat.hp[idx]||0,speed:cat.speed[idx]||0};
  const name=String(g?.name||'');
  if(g.category==='consommable')return {...base};
  if(GEAR_KEYWORDS.speed.test(name))base.speed+=idx>=2?2:1;
  if(GEAR_KEYWORDS.hp.test(name))base.hp+=idx>=3?3:2;
  if(GEAR_KEYWORDS.atk.test(name))base.atk+=idx>=3?2:1;
  for(const e of g.effects||[]){const w=BOOST_EFFECT_WEIGHTS[e.op]||BOOST_EFFECT_WEIGHTS[e.type]||null;if(!w)continue;base.atk+=(w.atk||0);base.hp+=(w.hp||0);base.speed+=(w.speed||0);}
  if(g.isDevilFruit){base.atk+=Math.ceil((idx+1)*0.8);base.hp+=Math.ceil((idx+1)*0.8);base.speed+=Math.ceil((idx+1)*0.6);}
  if(g.category==='armure')base.speed=Math.max(0,base.speed);
  base.atk=Math.min(base.atk,30);base.hp=Math.min(base.hp,34);base.speed=Math.min(base.speed,22);
  return base;
}
export function gearBoostSummary(g){const b=gearBaseBoosts(g),parts=[];if(b.atk)parts.push(`ATQ +${b.atk} %`);if(b.hp)parts.push(`PV +${b.hp} %`);if(b.speed)parts.push(`VIT +${b.speed} %`);return parts;}
function withGearStats(g){const boosts=gearBaseBoosts(g);return {...g,...boosts,baseBoosts:boosts,boostSummary:gearBoostSummary(g)};}

export function catalog(worlds=WORLDS){const ws=WORLDS.filter(w=>worlds.includes(w)),key=ws.join('+');if(!ws.length)throw Error('Choisis au moins un univers.');if(cache.has(key))return cache.get(key);const c=registry25(ws);const heroes=c.heroes.map(h=>({...h,legacyRarity:h.rarity,rarity:h.rarity7,portrait:APPROVED_ART[h.id]?.path||PORTRAITS40[h.id]?.path||RECOVERED_ART[h.id]?.path||h.portrait,artStatus:APPROVED_ART[h.id]?.status||PORTRAITS40[h.id]?.status||RECOVERED_ART[h.id]?.status||h.portraitStatus,effects:h.rarity7==='common'?minor(h):h.effects.map(e=>({...e})),effectCount:h.effectSlots7}));const gearPortrait=g=>{const rec=artRecord43(g);return rec?{portrait:rec.path,artStatus:rec.status||'SOURCE_APPROVED'}:{portrait:g.portrait||null,artStatus:g.artStatus||'MISSING'};};const items=c.items.map(g=>{const art=gearPortrait(g);return withGearStats({...g,legacyRarity:g.rarity,rarity:g.rarity7,portrait:art.portrait,artStatus:art.artStatus,effects:g.effects.map(e=>({...e}))});});const relics=RELICS25.filter(x=>ws.includes(x.universe)).map(x=>{const art=gearPortrait(x);return {...x,portrait:art.portrait,artStatus:art.artStatus};});const result={worlds:ws,heroes,items,relics,N:heroes.length,byId:new Map([...heroes,...items,...relics].map(x=>[x.id,x]))};cache.set(key,result);return result;}
export const all=()=>catalog();
export const uid=()=>globalThis.crypto?.randomUUID?.()||Date.now().toString(36)+Math.random().toString(36).slice(2);
export function random(r){r.draws=(r.draws||0)+1;return seededRandom(r.seed+':'+r.draws)();}
export const take=(r,a)=>a[Math.min(a.length-1,Math.floor(random(r)*a.length))];
export function shuffle(r,a){const b=[...a];for(let i=b.length-1;i>0;i--){const j=Math.floor(random(r)*(i+1));[b[i],b[j]]=[b[j],b[i]]}return b;}
export const power=h=>(h.attack||0)+(h.maxHp||0)+(h.speed||0);
export function unique(r,pool,n){const seen=new Set();return shuffle(r,pool).filter(x=>!seen.has(x.person||x.id)&&seen.add(x.person||x.id)).slice(0,n);}
export function createRun(worlds,{seed,mode='adventure'}={}){const c=catalog(worlds);const r={schema:40,id:uid(),seed:seed||uid(),seeded:!!seed,draws:0,worlds:c.worlds,phase:'draft',act:0,step:0,lane:null,coins:100,units:[],items:[],dead:[],relics:[],activeRelics:[],history:[],trail:[],draftStep:0,revision:0,mode,difficulty:mode==='challenge'?1.28:mode==='discovery'?.84:1,startedAt:Date.now(),catalogVersion:25};r.map=makeMap(r);r.offers=draftOffers(r);return r;}
export function initialBounds(band,N){const b=DRAFT_BANDS[band];return {lo:Math.max(1,Math.round((b.lo||1)*N/600)),hi:Math.max(1,Math.min(N,Math.round(b.hi*N/600)))};}
export function unit(h,finish='black'){const mul=finishMultiplier(finish);return {uid:uid(),cardId:h.id,person:h.person,name:h.name,finish,level:1,wins:0,attack:Math.round(h.attack*mul),maxHp:Math.round(h.maxHp*mul),speed:Math.round(h.speed*mul),hp:Math.round(h.maxHp*mul),weapon:null,armor:null};}
export function draftOffers(r){const c=catalog(r.worlds),hero=r.draftStep<5,seen=new Set(r.units.map(u=>u.person)),used=new Set(),bands=['midA','midB','mystery'];
if(hero){
  return bands.map((band,i)=>{
    const {lo,hi}=initialBounds(band,c.N);
    let pool=c.heroes.filter(h=>!seen.has(h.person)&&!used.has(h.person)&&h.poolRank>=lo&&h.poolRank<=hi);
    if(pool.length<1)pool=c.heroes.filter(h=>!seen.has(h.person)&&!used.has(h.person));
    if(pool.length<1)pool=c.heroes.filter(h=>!seen.has(h.person));
    const h=take(r,pool);if(h)used.add(h.person);
    return {id:h.id,finish:random(r)<.5?'white':'black',hidden:i===2,token:uid(),band,bounds:{lo,hi},sourceSize:c.N};
  });
}
let pool=c.items.filter(g=>g.category==='arme'&&RARITIES.indexOf(g.rarity)<=2&&!r.items.some(i=>i.cardId===g.id));
if(pool.length<3)pool=c.items.filter(g=>g.category==='arme'&&!r.items.some(i=>i.cardId===g.id));
return unique(r,pool,3).map((h,i)=>({id:h.id,finish:random(r)<.5?'white':'black',hidden:i===2,token:uid()}));}
export function chooseDraft(r,token){if(r.phase!=='draft')return false;const o=r.offers.find(x=>x.token===token);if(!o)return false;const h=catalog(r.worlds).byId.get(o.id);if(r.draftStep<5)r.units.push(unit(h,o.finish));else r.items.push({uid:uid(),cardId:h.id,finish:o.finish});r.draftStep++;r.revision++;if(r.draftStep===7){r.phase='map';r.originPower=r.units.reduce((n,u)=>n+power(u),0)/5;r.offers=[]}else r.offers=draftOffers(r);return true;}
export function makeMap(r){const kinds=['normal','normal','event','shop','normal','rest','elite','treasure'];return Array.from({length:10},(_,row)=>Array.from({length:row===0||row===9?1:3},(_,lane)=>({id:r.act+':'+row+':'+(row===0||row===9?1:lane),row,lane:row===0||row===9?1:lane,kind:row===9?'boss':row===0?'normal':row===8?'rest':take(r,kinds),done:false})));}
export function reachable(r){if(r.phase!=='map')return [];const row=r.map[r.step]||[];if(r.step===0)return row.length?[row.find(n=>n.lane===1)||row[0]]:[];return row.filter(n=>r.lane==null||Math.abs(n.lane-r.lane)<=1||n.row===9);}
export function enterNode(r,id){const n=reachable(r).find(n=>n.id===id);if(!n)return false;r.node=n;r.lane=n.lane;r.trail.push(id);r.revision++;if(['normal','elite','boss'].includes(n.kind)){r.enemies=encounter(r,n.kind);r.phase='prepare'}else if(n.kind==='shop'){r.phase='shop';r.shopMode=null;r.shopRerollCost=25;r.stock=makeStock(r)}else if(n.kind==='treasure'){r.phase='treasure';r.rewards=treasureOffers(r);r.rewardStage=0}else if(n.kind==='rest')r.phase='rest';else{r.phase='event';r.event=take(r,EVENTS)}return true;}
export function encounter(r,kind='normal'){
  /* Pool ÷ 10 waves, évolutif : B = round((N/10)*(vague + cran)); cran elite=+1, boss=+2 */
  const c=catalog(r.worlds),N=c.N,wave=Math.max(1,r.act*10+r.step+1),diff=r.difficulty||1;
  const cran=({normal:0,elite:1,boss:2}[kind]||0);
  let B=Math.max(1,Math.round((N/10)*(wave+cran)*diff));
  const minimum=Math.ceil(B/N);
  let k=Math.max(minimum, kind==='boss'?5:kind==='elite'?4:3);
  if(wave>=10)k=Math.max(5,k);
  k=Math.max(1,Math.min(k,B,5));
  if(B>k*N)B=k*N;
  const bridge={rng:seedState(String(r.seed)+':enc:'+r.act+':'+r.step+':'+kind+':'+r.draws)};
  let ranks;
  try{ranks=distributeExact(bridge,N,B,k);}catch{ranks=Array.from({length:k},(_,i)=>Math.max(1,Math.min(N,Math.round(((i+.5)*B)/k))));}
  const used=new Set();
  return ranks.map((rank)=>{
    let h=c.heroes[rank-1];
    if(h&&!used.has(h.person)){used.add(h.person);const u=unit(h);u.rank=h.poolRank;return u;}
    let best=null,bestDist=Infinity;
    for(const cand of c.heroes){
      if(used.has(cand.person))continue;
      const d=Math.abs(cand.poolRank-rank);
      if(d<bestDist){best=cand;bestDist=d;}
    }
    h=best||c.heroes[Math.min(N-1,Math.max(0,rank-1))]||c.heroes[0];
    used.add(h.person);
    const u=unit(h);u.rank=h.poolRank;return u;
  });
}
export function equippedCard(r,u){const c=catalog(r.worlds),h=c.byId.get(u.cardId);const gear=[u.weapon,u.armor].map(id=>r.items.find(x=>x.uid===id)).filter(Boolean).map(e=>({...c.byId.get(e.cardId),finish:e.finish}));const boosts=gear.map(g=>{const b=gearBaseBoosts(g);const mul=gearMultiplier(g.finish);return {atk:Math.round(b.atk*mul),hp:Math.round(b.hp*mul),speed:Math.round(b.speed*mul)};});const total=boosts.reduce((a,b)=>({atk:a.atk+b.atk,hp:a.hp+b.hp,speed:a.speed+b.speed}),{atk:0,hp:0,speed:0});const effects=[...h.effects.map(e=>({...e,key:u.uid+':'+e.key})),...gear.flatMap((g,i)=>g.effects.map(e=>({...e,key:u.uid+':g'+i+':'+e.key,strength:(e.strength||1)*finishMultiplier(g.finish)}))),...relicEffects({...r,units:r.units,catalogVersion:25},u)];return {...h,attack:Math.round(u.attack*(1+total.atk/100)),maxHp:Math.round(u.maxHp*(1+total.hp/100)),speed:Math.max(1,Math.round(u.speed*(1+total.speed/100))),effects,gearBoosts:total,gearBoostDetail:boosts};}
export function startBattle(r){if(r.phase!=='prepare'||!r.units.length)return false;const a=r.units.slice(0,5),c=catalog(r.worlds);r.battle=runArenaBattle(a.map(u=>equippedCard(r,u)),r.enemies.map(u=>({...c.byId.get(u.cardId),...u,id:u.cardId,effects:c.byId.get(u.cardId).effects})),{seed:r.seed+':combat:'+r.act+':'+r.step,maxRounds:30,hpRatiosA:a.map(u=>u.hp/u.maxHp)});r.played=a.map(u=>u.uid);r.phase='combat';r.cursor=0;r.revision++;return true;}
export function levelUnit(u){u.wins++;const lvl=1+[2,5,9,14].filter(n=>u.wins>=n).length;if(lvl>u.level){const factor=1.1**(lvl-u.level),ratio=u.hp/u.maxHp;for(const k of ['attack','maxHp','speed'])u[k]=Math.round(u[k]*factor);u.hp=Math.max(1,Math.round(u.maxHp*ratio));u.level=lvl;return true}return false;}
export function completeBattle(r){if(r.phase!=='combat')return false;const b=r.battle;r.levelUps=[];r.evolutions=[];for(const [i,id] of r.played.entries()){const u=r.units.find(u=>u.uid===id),f=b.final.find(f=>f.uid==='A-'+i);if(!u||!f)continue;if(!f.alive){r.dead.push({...u,hp:0});r.units=r.units.filter(x=>x.uid!==u.uid);r.items=r.items.filter(g=>g.uid!==u.weapon&&g.uid!==u.armor)}else{u.hp=Math.max(1,Math.round(u.maxHp*f.hp/f.maxHp));if(b.winner==='A'){if(levelUnit(u))r.levelUps.push({uid:u.uid,name:u.name,level:u.level});const evolution=tryEvolveUnit(r,u,catalog(r.worlds));if(evolution)r.evolutions.push(evolution);u.hp=Math.min(u.maxHp,u.hp+Math.round(u.maxHp*.25))}}}
const entry={act:r.act,step:r.step,kind:r.node?.kind||'normal',win:b.winner==='A',rounds:b.rounds,alive:r.units.length};r.history.push(entry);r.revision++;if(!entry.win||!r.units.length){r.phase='end';r.outcome='defeat';r.endedAt=Date.now();return true}r.coins+=30+8*r.act+(r.node.kind==='boss'?50:0);r.rewardStage=0;r.rewards=rewardOffers(r,'hero');r.phase='reward';return true;}
export function treasureOffers(r){const c=catalog(r.worlds);const bag=[];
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
export function rewardOffers(r,kind){const c=catalog(r.worlds);if(kind==='relic'){const relic=take(r,c.relics.filter(x=>!r.relics.includes(x.id)&&x.tier<=Math.min(4,1+r.act+(r.node?.kind==='boss'?1:0))));return relic?[{type:'heal',amount:.25,token:uid()},{type:'relic',id:relic.id,token:uid()}]:[{type:'heal',amount:.30,token:uid()}]}
const seen=new Set(r.units.map(u=>u.person));let pool=kind==='hero'?c.heroes.filter(h=>!seen.has(h.person)&&h.percentile<Math.min(.95,.39+r.act*.12+r.step*.015)&&h.percentile>.15+r.act*.06):c.items.filter(x=>RARITIES.indexOf(x.rarity)<=Math.min(6,2+r.act+(r.node?.kind==='boss'?1:0))&&(x.category!=='consommable'||random(r)>.5));if(pool.length<3)pool=kind==='hero'?c.heroes.filter(h=>!seen.has(h.person)):c.items;return unique(r,pool,3).map((h,i)=>({type:kind,id:h.id,hidden:i===2,finish:random(r)<.1?'gold':random(r)<.5?'white':'black',token:uid()}));}
export function chooseReward(r,token){if(r.phase!=='reward')return false;const o=r.rewards.find(o=>o.token===token);if(!o)return false;const c=catalog(r.worlds);if(o.type==='hero')r.units.push(unit(c.byId.get(o.id),o.finish));if(o.type==='gear')r.items.push({uid:uid(),cardId:o.id,finish:o.finish});if(o.type==='relic'){r.relics.push(o.id);if(r.activeRelics.length<3)r.activeRelics.push(o.id)}if(o.type==='heal')heal(r,o.amount);if(o.type==='coins')r.coins+=o.amount;r.revision++;r.lastReward=o;r.rewardStage++;if(r.rewardStage===1)r.rewards=rewardOffers(r,'gear');else if(r.rewardStage===2){r.coins+=45+10*r.act;r.rewards=rewardOffers(r,'relic');}else nextNode(r);return true;}
export function heal(r,n){for(const u of r.units)if(u.hp>0)u.hp=Math.min(u.maxHp,u.hp+Math.round(u.maxHp*n));}
export function nextNode(r){if(r.node)r.node.done=true;r.step++;r.revision++;if(r.step===10){r.phase='chapter';r.coins+=75;heal(r,1)}else r.phase='map';}
export function nextChapter(r){if(r.phase!=='chapter')return false;r.act++;r.step=0;r.lane=null;r.map=makeMap(r);r.phase='map';return true;}
export function retire(r){r.phase='end';r.outcome='retreat';r.endedAt=Date.now();r.revision++;return true;}
export function makeStock(r){const c=catalog(r.worlds);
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
 for(const g of gear)out.push({id:g.id,type:'gear',cost:Math.max(25,22+RARITIES.indexOf(g.rarity)*14),finish:random(r)<.12?'gold':random(r)<.45?'white':'black',hidden:false});
 if(relic)out.push({id:relic.id,type:'relic',cost:40+10*r.act+(relic.tier||1)*8,finish:'black',hidden:false});
 if(mystery)out.push({id:mystery.id,type:'hero',cost:60+Math.round(mystery.percentile*80),finish:random(r)<.15?'gold':'black',hidden:true});
 return out.map(o=>({...o,token:uid(),bought:false}));
}
export function shopRerollPrice(r){return Math.max(25,r.shopRerollCost|0||25);}
export function rerollShop(r){if(r.phase!=='shop'||r.shopMode==='sell')return false;const cost=shopRerollPrice(r);if(r.coins<cost)return false;r.coins-=cost;r.shopRerollCost=cost*2;r.stock=makeStock(r);r.revision++;return true;}
export function buy(r,token){if(r.phase!=='shop')return false;const o=r.stock.find(x=>x.token===token);if(!o||o.bought||r.coins<o.cost)return false;const c=catalog(r.worlds);const card=c.byId.get(o.id);if(!card)return false;if(o.type==='hero'&&r.units.some(u=>u.person===card.person))return false;r.coins-=o.cost;o.bought=true;if(o.type==='hero')r.units.push(unit(card,o.finish||'black'));else if(o.type==='relic'){r.relics.push(o.id);if(r.activeRelics.length<3)r.activeRelics.push(o.id)}else r.items.push({uid:uid(),cardId:o.id,finish:o.finish||'black'});r.revision++;return true;}
export function gearCat(g){if(!g)return null;if(g.category==='arme')return 'arme';if(g.category==='armure')return 'armure';if(g.category==='outil')return 'outil';return null;}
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
export function sell(r,{kind,uid:id,cardId}={}){if(r.phase!=='shop'&&!(r.phase==='event'&&r.event?.id==='market'))return false;const c=catalog(r.worlds);if(kind==='unit'){if(r.units.length<=1)return false;const i=r.units.findIndex(u=>u.uid===id);if(i<0)return false;const u=r.units[i],h=c.byId.get(u.cardId);const price=Math.max(8,12+RARITIES.indexOf(h.rarity7||h.rarity)*10+(u.finish==='infinite'?20:u.finish==='ultimate'?16:u.finish==='gold'?12:u.finish==='white'?4:0));for(const slot of ['weapon','armor']){if(u[slot]){const it=r.items.find(x=>x.uid===u[slot]);if(it){/* keep item in bag */}u[slot]=null}}r.units.splice(i,1);r.coins+=price;r.revision++;return {price,name:h.name}}if(kind==='item'){const i=r.items.findIndex(x=>x.uid===id);if(i<0)return false;const it=r.items[i],g=c.byId.get(it.cardId);for(const u of r.units)for(const slot of ['weapon','armor'])if(u[slot]===id)u[slot]=null;const price=Math.max(6,8+RARITIES.indexOf(g.rarity)*8+(it.finish==='infinite'?16:it.finish==='ultimate'?13:it.finish==='gold'?10:0));r.items.splice(i,1);r.coins+=price;r.revision++;return {price,name:g.name}}return false;}
export function unequip(r,id){if(r.phase==='combat')return false;for(const u of r.units)for(const slot of ['weapon','armor'])if(u[slot]===id)u[slot]=null;return true;}
export function swap(r,id,index=0){if(!['prepare','map','shop','rest','event','reward'].includes(r.phase)||index<0||index>=5)return false;const i=r.units.findIndex(u=>u.uid===id);if(i<0||!r.units[index])return false;[r.units[i],r.units[index]]=[r.units[index],r.units[i]];return true;}
export const EVENTS=[{id:'market',name:'Le comptoir ambulant',text:'Un marchand de passage rachète tes cartes en trop — personnages ou équipements.',choices:[['browse','Ouvrir le comptoir','Vendre des cartes contre des zénis.'],['coins','Marchander un pourboire','Gagne 30 zenis.']]},{id:'spring',name:'La source de lune',text:'Une eau claire se fraie un chemin entre les pierres. Le calme revient.',choices:[['heal','Se ressourcer','Rend 25 % des PV à tous les survivants.'],['coins','Chercher dans les ruines','Gagne 45 zénis.']]},{id:'forge',name:'La forge oubliée',text:'Un ancien artisan propose de préparer tes guerriers pour la suite.',choices:[['train','Entraîner l’équipe','ATQ +5 % pour les survivants.'],['gear','Recevoir une arme','Un équipement de ton univers.']]},{id:'crossing',name:'Le passage du veilleur',text:'Un veilleur protège la route. Une offrande peut ouvrir la voie.',choices:[['pay','Payer le passage','−25 zénis et soin de 50 %.'],['risk','Passer par les falaises','−10 % PV, +60 zénis.']]},{id:'recruit',name:'Une rencontre sous les étoiles',text:'Un voyageur souhaite partager un morceau de route avec toi.',choices:[['hero','Accueillir le voyageur','Un nouvel allié rejoint la réserve.'],['train','Échanger ses techniques','VIT +5 % aux survivants.']]}];
export function resolveEvent(r,choice){if(r.phase!=='event'||!r.event.choices.some(x=>x[0]===choice))return false;if(choice==='pay'&&r.coins<25)return false;if(choice==='browse'){r.phase='shop';r.stock=[];r.shopMode='sell';r.revision++;return true;}if(choice==='heal')heal(r,.25);if(choice==='coins')r.coins+=r.event?.id==='market'?30:45;if(choice==='train')for(const u of r.units)u[r.event.id==='recruit'?'speed':'attack']=Math.round(u[r.event.id==='recruit'?'speed':'attack']*1.05);if(choice==='pay'){r.coins-=25;heal(r,.5)}if(choice==='risk'){for(const u of r.units)u.hp=Math.max(1,Math.round(u.hp*.9));r.coins+=60}if(choice==='hero'){const o=rewardOffers(r,'hero')[0];if(o)r.units.push(unit(catalog(r.worlds).byId.get(o.id),o.finish||'black'))}if(choice==='gear'){const o=rewardOffers(r,'gear')[0];if(o)r.items.push({uid:uid(),cardId:o.id,finish:o.finish})}nextNode(r);return true;}
export function summary(r){const c=catalog(r.worlds);return {id:r.id,seed:r.seed,worlds:r.worlds,act:r.act,outcome:r.outcome||'ongoing',wins:r.history.filter(x=>x.win).length,bosses:r.history.filter(x=>x.win&&x.kind==='boss').length,depth:r.act*10+r.step,date:r.endedAt||Date.now(),team:[...r.units,...r.dead].map(u=>({...u,name:c.byId.get(u.cardId)?.name||u.name})),replay:r.battle||null};}
export function validateRun(r){if(!r||r.schema!==40||!Array.isArray(r.worlds)||!r.worlds.length||r.worlds.some(w=>!WORLDS.includes(w)))throw Error('Sauvegarde V40 invalide.');if(!['draft','map','prepare','combat','reward','shop','event','rest','chapter','end'].includes(r.phase))throw Error('Phase inconnue.');const c=catalog(r.worlds);if(!Array.isArray(r.units)||r.units.some(u=>!c.byId.has(u.cardId)||![u.attack,u.maxHp,u.hp,u.speed].every(Number.isFinite)||u.hp<0||u.hp>u.maxHp||u.maxHp<=0))throw Error('Équipe invalide.');if(!Array.isArray(r.items)||r.items.some(g=>!c.byId.has(g.cardId)))throw Error('Équipement invalide.');if(!Array.isArray(r.map)||r.map.length!==10||!Number.isInteger(r.step)||r.step<0||r.step>10)throw Error('Carte invalide.');if(r.phase==='combat'&&(!r.battle||!Array.isArray(r.battle.events)||!r.battle.events.length||!Array.isArray(r.battle.final)))throw Error('Replay de combat invalide.');if(r.phase==='draft'&&(!Array.isArray(r.offers)||r.offers.some(o=>!c.byId.has(o.id))))throw Error('Offres de draft invalides.');if(r.phase==='prepare'&&(!Array.isArray(r.enemies)||!r.enemies.length))throw Error('Rencontre invalide.');return r;}
export function migrateLegacy(old){if(!old||!Array.isArray(old.units)||!old.worlds?.length)throw Error('Ancienne sauvegarde non reconnue.');const r=createRun(old.worlds);const c=catalog(r.worlds);r.units=old.units.filter(u=>c.byId.has(u.cardId)).map(u=>({...unit(c.byId.get(u.cardId),u.finish||'black'),...u,level:Math.max(1,Math.min(5,u.level||1)),hp:Math.min(u.hp,u.maxHp)}));if(!r.units.length)throw Error('Aucun allié compatible dans cette sauvegarde.');r.items=(old.items||[]).filter(g=>c.byId.has(g.cardId));r.coins=Math.max(0,old.coins||0);r.act=Math.max(0,old.act||0);r.step=Math.min(9,old.step||0);r.draftStep=7;r.phase='map';r.map=makeMap(r);r.history=old.history||[];r.originPower=r.units.slice(0,5).reduce((s,u)=>s+power(u),0)/Math.min(5,r.units.length);r.migratedFrom=old.releaseVersion||old.version||'V39';return validateRun(r);}
export function battleTeams(a,b,seed='ARCADE'){return runArenaBattle(a,b,{seed,maxRounds:30});}
export function createMini(mode,worlds,seed=uid()){const c=catalog(worlds),m={schema:40,mode,worlds,seed,draws:0,phase:'play',round:0,score:0,lives:3,team:[],enemy:[],budget:100,offers:[],slots:Array(5).fill(null),history:[],selected:[],flipped:[],matched:[],moves:0};if(mode==='pairs'){const p=unique(m,c.heroes,6).map(h=>h.id);m.board=shuffle(m,[...p,...p])}else if(['intruder','relay'].includes(mode))prepareMemory(m);else if(mode==='rank'){m.queue=unique(m,c.heroes,5).map(h=>h.id)}else if(mode==='duel')duelNext(m);else if(mode==='draft')miniDraftOffers(m);else if(mode==='tournament'){m.team=unique(m,c.heroes.filter(h=>h.percentile>.3&&h.percentile<.6),5).map(h=>h.id);m.phase='prepare'}else m.phase='select';return m;}
export const miniPrice=(h,N)=>10+Math.round(((h.poolRank||1)/Math.max(1,N||600))*18);
export function miniDraftOffers(m){const c=catalog(m.worlds),persons=new Set(m.team.map(id=>c.byId.get(id).person));const available=c.heroes.filter(h=>!persons.has(h.person)&&miniPrice(h,c.N)<=m.budget-(4-m.team.length)*10);m.offers=unique(m,available,3).map(h=>h.id);if(!m.offers.length)throw Error('Budget insuffisant.');}
export function miniDraftPick(m,id){if(m.mode!=='draft'||m.phase!=='play'||!m.offers.includes(id)||m.team.length>=5)return false;const h=catalog(m.worlds).byId.get(id);m.budget-=miniPrice(h,catalog(m.worlds).N);m.team.push(id);if(m.team.length===5)m.phase='prepare';else miniDraftOffers(m);return true;}
export function miniBattle(m){const c=catalog(m.worlds);if(m.team.length!==5)return false;const avg=m.team.reduce((n,id)=>n+c.byId.get(id).percentile,0)/5;const pool=c.heroes.filter(h=>Math.abs(h.percentile-(avg+(m.mode==='tournament'?(m.round-1)*.025:0)))<.10);m.enemy=m.customEnemy?.length===5?m.customEnemy:unique(m,pool.length>=5?pool:c.heroes,5).map(h=>h.id);m.battle=battleTeams(m.team.map(id=>c.byId.get(id)),m.enemy.map(id=>c.byId.get(id)),m.seed+':'+m.round);m.phase='combat';m.cursor=0;return true;}
export function miniFinish(m){if(m.phase!=='combat')return false;const won=m.battle.winner==='A';m.history.push({win:won,rounds:m.battle.rounds});if(won)m.score++;m.phase=m.mode==='tournament'&&won&&m.round<2?'round-win':'result';return true;}
export function duelNext(m){const c=catalog(m.worlds);m.choices=unique(m,c.heroes,2).map(h=>h.id);m.answer=null;}
export function duelPick(m,id){if(m.answer||m.phase!=='play'||!m.choices.includes(id))return false;const c=catalog(m.worlds),best=[...m.choices].sort((a,b)=>power(c.byId.get(b))-power(c.byId.get(a)))[0];m.answer={id,best,correct:id===best};m.score+=id===best?1:0;m.lives-=id===best?0:1;m.round++;return true;}
export function rankPick(m,index){if(m.mode!=='rank'||m.phase!=='play'||m.slots[index])return false;m.slots[index]=m.queue[m.round++];if(m.round===5){const c=catalog(m.worlds),order=[...m.queue].sort((a,b)=>power(c.byId.get(b))-power(c.byId.get(a)));m.score=m.slots.reduce((n,id,i)=>n+(id===order[i]?1:0),0);m.phase='result'}return true;}
export function prepareMemory(m){const c=catalog(m.worlds),p=unique(m,c.heroes,10).map(h=>h.id);m.input=[];m.phase='observe';if(m.mode==='intruder'){m.observe=p.slice(0,5);m.answer=p[5];m.choices=shuffle(m,[p[0],p[1],p[5]])}else{m.board=p.slice(0,9);m.sequence=shuffle(m,[0,1,2,3,4,5,6,7,8]).slice(0,m.round+3)}}
export function memoryPick(m,i){if(m.phase!=='play'||!Number.isInteger(i))return false;if(m.mode==='pairs'){if(i<0||i>=12||m.flipped.includes(i)||m.matched.includes(i)||m.flipped.length===2)return false;m.flipped.push(i);if(m.flipped.length===2){m.moves++;if(m.board[m.flipped[0]]===m.board[m.flipped[1]]){m.matched.push(...m.flipped);m.flipped=[];m.score++;if(m.score===6)m.phase='result'}else m.phase='mismatch'}}else if(m.mode==='intruder'){if(i<0||i>2)return false;m.correct=m.choices[i]===m.answer;m.score+=m.correct?1:0;m.phase='feedback';m.round++}else{if(i<0||i>8)return false;const ok=i===m.sequence[m.input.length];m.input.push(i);if(!ok){m.lives--;m.correct=false;m.phase=m.lives<=0?'result':'feedback'}else if(m.input.length===m.sequence.length){m.score++;m.round++;m.correct=true;m.phase=m.round===3?'result':'feedback'}}return true;}
export function memoryNext(m){if(m.phase==='observe'){m.phase='play';return true}if(m.phase==='mismatch'){m.flipped=[];m.phase='play';return true}if(m.phase==='feedback'){if(m.mode==='intruder'&&m.round===5)m.phase='result';else prepareMemory(m);return true}return false;}
