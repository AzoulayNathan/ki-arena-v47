import {registry} from './catalog.js';
import {pick} from '../survival/random.js';
import {collectionState} from './collection-rewards.js';
import {isSpecialEdition} from '../arena/rules.js';
function unitEdition(r,cardId){
  if(isSpecialEdition(r.seed,cardId))return 'special';
  if(r.useCollection){
    try{if(collectionState().cards.some(x=>x.id===cardId&&(x.finish==='gold'||x.finish==='special')))return 'special';}catch{}
  }
  return 'normal';
}

/** Reference bands for a pool of N=600; always scaled with *N/600. */
export const DRAFT_BANDS=Object.freeze({
  midA:{lo:50,hi:70},
  midB:{lo:35,hi:85},
  mystery:{lo:15,hi:100},
});
export const START_RULES='20.0.0';
export const START_HERO_PICKS=5;
export const START_WEAPON_PICKS=3;
export const START_DRAFT_PICKS=START_HERO_PICKS+START_WEAPON_PICKS;

const heroCache=new Map();
const weaponCache=new Map();

export function initialPool(worlds,statsMode){
  const c=registry(worlds,statsMode);
  if(!heroCache.has(c.key))heroCache.set(c.key,[...c.heroes].sort((a,b)=>(a.attack+a.maxHp+a.speed)-(b.attack+b.maxHp+b.speed)||(a.id<b.id?-1:1)).map((h,i)=>({...h,globalRank:i+1})));
  return heroCache.get(c.key);
}

function weaponPower(g){
  // Tier first so zero-stat epic/rare (e.g. HXH needles) never rank as starter-weak.
  return (g.tier||1)*1000+((g.atk||0)+(g.shield||0)+(g.heal||0));
}
export function weaponPool(worlds,statsMode){
  const c=registry(worlds,statsMode);
  if(!weaponCache.has(c.key))weaponCache.set(c.key,[...c.weapons].sort((a,b)=>weaponPower(a)-weaponPower(b)||(a.id<b.id?-1:1)).map((g,i)=>({...g,globalRank:i+1})));
  return weaponCache.get(c.key);
}

/** Bounds always proportional to N (example values are for N=600). */
export function initialBounds(band,N){
  const b=DRAFT_BANDS[band];
  return {lo:Math.max(1,Math.round(b.lo*N/600)),hi:Math.max(1,Math.round(b.hi*N/600))};
}

function ownedHeroIds(r){
  if(!r.useCollection)return null;
  try{
    const ids=new Set(collectionState().cards.map(o=>o.id));
    return ids.size?ids:null;
  }catch{return null;}
}

function generateHeroes(r){
  const c=registry(r.worlds,r.statsMode,r.catalogVersion||null),full=initialPool(r.worlds,r.statsMode);
  const persons=new Set([...r.units,...r.dead].map(u=>c.byId.get(u.cardId).person));
  const offeredPeople=new Set(),represented=new Set(r.units.map(u=>c.byId.get(u.cardId).universe));
  const owned=ownedHeroIds(r);
  const weakMax=initialBounds('mystery',c.N).hi;
  const possibleWorlds=new Set(full.filter(h=>h.globalRank<=weakMax&&!persons.has(h.person)&&(owned?owned.has(h.id):true)).map(h=>h.universe));
  return ['midA','midB','mystery'].map((band,i)=>{
    const bounds=initialBounds(band,c.N);
    const heroes=full.filter(h=>h.globalRank>=bounds.lo&&h.globalRank<=bounds.hi&&h.rarity!=='legendary'&&!persons.has(h.person)&&!offeredPeople.has(h.person)&&(owned?owned.has(h.id):true)&&(represented.size?represented.has(h.universe)||possibleWorlds.has(h.universe):true));
    const base={token:'start-'+r.step+'-'+i+'-'+r.rng.toString(36),kind:'hero',band,revealed:i<2,typeRoll:0,safety:false,sourceSize:c.N,bounds};
    if(!heroes.length)return {...base,id:null,disabled:true,reason:owned?'Aucun allié débloqué dans cette bande.':'Aucun allié disponible ici.'};
    const h=pick(r,heroes);offeredPeople.add(h.person);
    return {...base,id:h.id,universe:h.universe,globalRank:h.globalRank};
  });
}

/** Same N=600 reference bands as heroes (*N/600), with a min window for tiny weapon catalogs. */
function weaponBounds(band,N){
  const b=DRAFT_BANDS[band],n=Math.max(1,N);
  let lo=Math.max(1,Math.round(b.lo*n/600));
  let hi=Math.max(lo,Math.min(n,Math.round(b.hi*n/600)));
  if(hi-lo+1<Math.min(3,n)){hi=Math.min(n,lo+2);lo=Math.max(1,hi-2);}
  return {lo,hi};
}
function generateWeapons(r){
  const c=registry(r.worlds,r.statsMode,r.catalogVersion||null),full=weaponPool(r.worlds,r.statsMode);
  const ownedIds=new Set(r.items.map(g=>g.cardId));
  const offered=new Set();
  const represented=new Set(r.units.map(u=>c.byId.get(u.cardId).universe));
  return ['midA','midB','mystery'].map((band,i)=>{
    const bounds=weaponBounds(band,full.length);
    const legal=g=>g.tier<=2&&!ownedIds.has(g.id)&&!offered.has(g.id)&&(represented.size?represented.has(g.universe):true);
    // Start draft: weak physical gear only (tier ≤2), never epic/legendary.
    let gear=full.filter(g=>g.globalRank>=bounds.lo&&g.globalRank<=bounds.hi&&legal(g));
    if(!gear.length)gear=full.filter(legal).slice(0,Math.max(3,bounds.hi));
    const base={token:'start-'+r.step+'-'+i+'-'+r.rng.toString(36),kind:'weapon',band,revealed:i<2,typeRoll:1,safety:false,sourceSize:full.length,bounds};
    if(!gear.length)return {...base,id:null,disabled:true,reason:'Aucune arme disponible ici.'};
    const g=pick(r,gear);offered.add(g.id);
    return {...base,id:g.id,universe:g.universe,globalRank:g.globalRank};
  });
}

function generate(r){
  return r.step<START_HERO_PICKS?generateHeroes(r):generateWeapons(r);
}

export function ensureStartDraft(r){
  if(r.phase!=='draft'||r.offers.length)return;
  r.draftRng=r.rng;
  r.offers=generate(r);
  if(r.offers.every(o=>o.disabled))throw Error('Aucune proposition de départ compatible.');
}

export function validateStartDraft(r){
  if(r.phase!=='draft')return true;
  if(!Number.isInteger(r.step)||r.step<0||r.step>=START_DRAFT_PICKS||r.units.length!==Math.min(r.step,START_HERO_PICKS)||r.items.length!==Math.max(0,r.step-START_HERO_PICKS)||r.dead.length||!Number.isInteger(r.draftRng))throw Error('Recrutement de départ invalide.');
  const copy={...r,rng:r.draftRng};
  const expected=generate(copy);
  if(copy.rng!==r.rng||JSON.stringify(expected)!==JSON.stringify(r.offers))throw Error('Propositions de départ altérées.');
  return true;
}

export function chooseStartDraft(r,token){
  if(r.phase!=='draft')return false;
  validateStartDraft(r);
  const o=r.offers.find(o=>o.token===token);
  if(!o||o.disabled)return false;
  const c=registry(r.worlds,r.statsMode,r.catalogVersion||null);
  if(r.step<START_HERO_PICKS){
    if(o.kind!=='hero')return false;
    const h=c.byId.get(o.id);
    r.units.push({uid:'u'+(++r.uid),cardId:h.id,level:1,wins:0,hp:h.maxHp,maxHp:h.maxHp,attack:h.attack,speed:h.speed,weapon:null,armor:null,edition:unitEdition(r,h.id),fromDraft:true});
  }else{
    if(o.kind!=='weapon')return false;
    const g=c.byItem.get(o.id);
    r.items.push({uid:'g'+(++r.uid),cardId:g.id,fromDraft:true});
  }
  r.step++;
  r.offers=[];
  if(r.step===START_DRAFT_PICKS){
    if(r.units.length<3)throw Error('Trois alliés sont nécessaires.');
    r.phase='map';
    delete r.draftRng;
  }else ensureStartDraft(r);
  return true;
}
