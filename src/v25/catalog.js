import {QUARANTINE40} from '../v40/quarantine.js';
import {PORTRAITS40} from '../v40/portraits.js';
import {art32} from '../v32/portrait-fixes.js';
import {art31} from '../v31/portrait-fixes.js';
import {art30} from '../v30/art.js';
import {rebalanceHeroes28} from '../v28/power.js';
import {art28} from '../v28/art.js';
import {fallback27} from './fallback-v27.js';
import {art27} from './art-v27.js';
import {FRUITS_V27} from './raw-fruits-v27.js';
import {RELICS25}from './relics.js';
import {HEROES as BASE_HEROES}from'./raw-heroes.js';import {ITEMS as BASE_ITEMS}from'./raw-items.js';import {BERSERK_HEROES}from'./raw-berserk-heroes.js';import {BERSERK_ITEMS}from'./raw-berserk-items.js';import {ALIASES}from'./raw-aliases.js';import {characterEffects25,equipmentEffects25}from'./effects.js';
const HEROES=rebalanceHeroes28([...BASE_HEROES,...BERSERK_HEROES].filter(h=>!QUARANTINE40.has(h.id)));
const ITEMS=[...BASE_ITEMS,...BERSERK_ITEMS,...FRUITS_V27].map(g=>({...g}));
// 33/27/21/15/4 by manga and equipment category; largest-remainder preserves exact N.
const RARITIES=['common','uncommon','rare','epic','legendary'],SHARES=[.33,.27,.21,.15,.04];
function quotas(n){const exact=SHARES.map(x=>x*n),q=exact.map(Math.floor),extra=n-q.reduce((a,b)=>a+b,0);const indexes=[0,1,2,3,4].sort((a,b)=>(exact[b]-q[b])-(exact[a]-q[a])||a-b);for(let i=0;i<extra;i++)q[indexes[i]]++;return q;}
const groups=new Map();for(const g of ITEMS){const k=g.universe+':'+g.category;if(!groups.has(k))groups.set(k,[]);groups.get(k).push(g);}
for(const group of groups.values()){
 const ordered=[...group].sort((a,b)=>(a.powerScore??(RARITIES.indexOf(a.rarity)+1)*100)-(b.powerScore??(RARITIES.indexOf(b.rarity)+1)*100)||a.id.localeCompare(b.id));
 const q=quotas(ordered.length);let start=0;for(let tier=0;tier<5;tier++){for(const g of ordered.slice(start,start+q[tier]))g.rarity=RARITIES[tier];start+=q[tier];}
}

// Seven-rarity cross-mode metadata. Legacy .rarity is preserved for historical combat rules.
export const RARITIES7=['common','uncommon','rare','super_rare','epic','legendary','divine'];
export const SHARES7=[25,21,17,14,11,8,4];
export const SLOTS7=[1,1,2,3,4,5,6];
export const GEAR_SLOTS7=[1,1,2,2,3,3,4];
function assignSeven(items,by,score){
 const groups=new Map();for(const item of items){const k=by(item);if(!groups.has(k))groups.set(k,[]);groups.get(k).push(item);}
 for(const a of groups.values()){
  a.sort((x,y)=>score(x)-score(y)||x.id.localeCompare(y.id));
  const exact=SHARES7.map(p=>a.length*p/100),q=exact.map(Math.floor),ordered=exact.map((v,i)=>[i,v-q[i]]).sort((a,b)=>b[1]-a[1]||a[0]-b[0]);
  const remaining=a.length-q.reduce((n,x)=>n+x,0);for(let i=0;i<remaining;i++)q[ordered[i][0]]++;
  let at=0;for(let i=0;i<7;i++)for(const h of a.slice(at,at+=q[i])){
   h.rarity7=RARITIES7[i];h.effectSlots7=h.category?GEAR_SLOTS7[i]:SLOTS7[i];
  }
 }
}
assignSeven(HEROES,h=>h.universe,h=>h.total??h.attack+h.maxHp+h.speed);
assignSeven(ITEMS,g=>g.universe+':'+g.category,g=>g.powerScore||0);
for(const relic of RELICS25){relic.category='relique';relic.powerScore=relic.tier*100;}
assignSeven(RELICS25,g=>g.universe+':relique',g=>g.powerScore||0);
export const WORLDS25=['DB','HXH','NARUTO','ONEPIECE','JOJO','BERSERK'];
const cache=new Map(),hash=s=>[...s].reduce((a,c)=>Math.imul(a^c.charCodeAt(0),16777619)>>>0,2166136261).toString(16);
export function registry25(ids,mode='raw'){const worlds=WORLDS25.filter(w=>ids?.includes(w));if(!worlds.length)throw Error('Choisis un univers.');const key='v25:'+worlds.join('+')+':'+mode;if(cache.has(key))return cache.get(key);const heroes=HEROES.filter(h=>worlds.includes(h.universe)).map(h=>({...h,effects:characterEffects25(h),portrait:PORTRAITS40[h.id]?.path||art32(h)||art31(h)||art30(h)||art28(h)||art27(h)||fallback27(h)||h.portrait,portraitStatus:PORTRAITS40[h.id]?.status||(art32(h)?'ILLUSTRATION_ORIGINALE_V32_NON_CANON':art31(h)?'ORIGINAL_ILLUSTRATION_V31':art30(h)?'ORIGINAL_ILLUSTRATION_V30':art28(h)?'ORIGINAL_ILLUSTRATION_V28':art27(h)?'ORIGINAL_ILLUSTRATION_V27':fallback27(h)?'FALLBACK_ART_V27_NON_CANON':h.portraitStatus),gameplayOrigin:h.contentPack==='KI_ARENA_BERSERK_1'?'EDITORIAL_GAMEPLAY_BERSERK':'EDITORIAL_GAMEPLAY_V25',strategyRole:'Tactique'})).sort((a,b)=>a.total-b.total||a.id.localeCompare(b.id)).map(h=>({...h,poolRank:h.powerRank28})),items=ITEMS.filter(g=>worlds.includes(g.universe)).map(g=>({...g,artCell:g.artCell??cell(g),artAtlas:g.artAtlas||(g.category==='arme'?'assets/v25/weapons-atlas.webp':'assets/v25/objects-atlas.webp'),effects:equipmentEffects25(g),powerScore:g.powerScore??(['common','uncommon','rare','epic','legendary'].indexOf(g.rarity)+1)*100+(g.tacticIndex||0)%35})),byId=new Map(heroes.map(h=>[h.id,h]));for(const [old,id]of Object.entries(ALIASES))if(byId.has(id))byId.set(old,byId.get(id));const c={worlds,key,N:heroes.length,heroes,items,gear:items,weapons:items.filter(g=>g.category==='arme'),equipment:items,byId,byItem:new Map(items.map(g=>[g.id,g])),hash:hash(JSON.stringify([32,heroes.map(h=>[h.id,h.source,h.effects]),items.map(g=>[g.id,g.effects]),RELICS25.filter(x=>worlds.includes(x.universe)).map(x=>[x.id,x.type,x.target,x.tier,x.name,x.params])]))};cache.set(key,c);return c;}
export function resolveAlias25(id){return ALIASES[id]||id;}

function cell(g){const n=g.name.toLowerCase();if(g.category==='arme'){if(/pêche|peche/.test(n))return 14;if(/arbal/.test(n))return 13;if(/fusil|carabine/.test(n))return 12;if(/pistolet|revolver|blaster|ray gun|laser|lance-ki/.test(n))return 11;if(/yo.yo/.test(n))return 9;if(/ballon|dodgeball/.test(n))return 8;if(/ventail|bash/.test(n))return 15;if(/shuriken|toiles/.test(n))return 10;if(/hache/.test(n))return 4;if(/marteau|masse/.test(n))return 3;if(/javelot|pieu|lance/.test(n))return 2;if(/dague|couteau|aiguille|ciseau/.test(n))return 5;if(/katana|nobunaga|yajirob|murasaki|kitetsu|enma|shusui|wad[ôo]|ichimonji/.test(n))return 6;if(/sabre/.test(n))return 7;if(/bâton|baton|nyoi|canne|tonfa/.test(n))return 1;return 0;}if(/bâton|baton|nyoi|canne|tonfa/.test(n))return 1;if(/fusil|pistolet|revolver|blaster/.test(n))return 2;if(/arc|fronde/.test(n))return 3;if(g.category==='arme')return 0;if(/brassard|gant|protège/.test(n))return 5;if(/cape|manteau|tunique|veste/.test(n))return 6;if(/bouclier|garde/.test(n))return 7;if(g.category==='armure')return 4;if(/scouter|lunette|lentille/.test(n))return 9;if(/parchemin|carte|carnet/.test(n))return 10;if(/chaîne|bracelet|insigne|collier/.test(n))return 11;if(g.category==='outil')return 8;if(/senzu|graine|ration/.test(n))return 12;if(/baume|bandage|trousse/.test(n))return 13;if(/cristal|talisman/.test(n))return 15;return 14;}
