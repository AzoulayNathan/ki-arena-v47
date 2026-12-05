/* Seven-tier shared schema: non-destructive adapter over V34 source catalog.
 * Original five-tier rarity remains available to legacy V34 battle engines.
 */
import {registry25,WORLDS25} from '../src/v25/catalog.js';
import {RELICS25} from '../src/v25/relics.js';
export const WORLDS=[...WORLDS25];
export const RARITIES=Object.freeze([
  {id:'common',label:'Commune',share:25,effects:0,gearEffects:1,cost:1,color:'#aeb9c4',direct:1},
  {id:'uncommon',label:'Peu commune',share:21,effects:1,gearEffects:1,cost:2,color:'#81cda1',direct:2},
  {id:'rare',label:'Rare',share:17,effects:2,gearEffects:2,cost:3,color:'#77c9fa',direct:3},
  {id:'super_rare',label:'Super rare',share:14,effects:3,gearEffects:2,cost:4,color:'#b9a2ff',direct:4},
  {id:'epic',label:'Épique',share:11,effects:4,gearEffects:3,cost:5,color:'#D94B57',direct:5},
  {id:'legendary',label:'Légendaire',share:8,effects:5,gearEffects:3,cost:6,color:'#f0be68',direct:6},
  {id:'divine',label:'Divine',share:4,effects:6,gearEffects:4,cost:7,color:'#F4F0E7',direct:8}
]);
export const RARITY_MAP=Object.fromEntries(RARITIES.map((r,i)=>[r.id,{...r,tier:i}]));
export const sumPercent=RARITIES.reduce((a,r)=>a+r.share,0);
export function quotas(n){const exact=RARITIES.map(r=>n*r.share/100),q=exact.map(Math.floor);let remain=n-q.reduce((a,b)=>a+b,0);const indices=exact.map((v,i)=>[i,v-q[i]]).sort((a,b)=>b[1]-a[1]||a[0]-b[0]);for(let i=0;i<remain;i++)q[indices[i][0]]++;return q;}
export function fnv(value){let h=2166136261;for(let i=0;i<String(value).length;i++){h^=String(value).charCodeAt(i);h=Math.imul(h,16777619);}return h>>>0;}
const semantic=/goku|vegeta|gohan|frieza|freezer|cell|buu|jotaro|dio|giorno|pucci|luffy|nami|zoro|sanji|naruto|sasuke|kakashi|itachi|madara|guts|griffith|meruem|gon|killua|hisoka|kurapika|netero/i;
const SKILLS={
 poison:{name:'Toxine',trigger:'attack',text:'Empoisonne la cible pendant 2 rounds.'},burn:{name:'Brûlure',trigger:'attack',text:'Inflige une brûlure persistante.'},bleed:{name:'Hémorragie',trigger:'attack',text:'Blessure persistante à chaque début de round.'},
 weaken:{name:'Faiblesse',trigger:'attack',text:'Réduit la force de la cible.'},slow:{name:'Entrave',trigger:'attack',text:'Réduit sa vitesse.'},stun:{name:'Interruption',trigger:'active',text:'Étourdit une cible. Recharge : 3 rounds.'},
 shield:{name:'Bouclier',trigger:'start',text:'Gagne un bouclier au début du round.'},ward:{name:'Garde',trigger:'start',text:'Gagne un bouclier au début du round.'},bastion:{name:'Bastion',trigger:'start',text:'Protège tous les alliés vivants.'},
 heal:{name:'Soin',trigger:'active',text:'Soigne un allié blessé. Recharge : 2 rounds.'},aid:{name:'Soutien',trigger:'active',text:'Soigne l’allié le plus faible.'},mend:{name:'Régénération',trigger:'start',text:'Récupère des PV au début du round.'},
 haste:{name:'Hâte',trigger:'start',text:'Augmente la vitesse.'},rally:{name:'Ralliement',trigger:'start',text:'Améliore l’attaque du groupe.'},inspire:{name:'Inspiration',trigger:'start',text:'Augmente l’attaque alliée.'},
 retaliate:{name:'Riposte',trigger:'hurt',text:'Rend une partie des dégâts subis.'},counter:{name:'Contre',trigger:'hurt',text:'Rend une partie des dégâts subis.'},
 leech:{name:'Vampirisme',trigger:'attack',text:'Récupère une part des dégâts infligés.'},drain:{name:'Drain',trigger:'attack',text:'Absorbe une partie de la force ennemie.'},
 taunt:{name:'Provocation',trigger:'start',text:'Attire les attaques normales.'},provoke:{name:'Provocation',trigger:'start',text:'Attire les attaques normales.'},
 cloak:{name:'Camouflage',trigger:'start',text:'Se camoufle jusqu’à son attaque.'},stealth:{name:'Camouflage',trigger:'start',text:'Évite le ciblage direct jusqu’à son attaque.'},
 double:{name:'Frappe double',trigger:'attack',text:'Une seconde attaque plus légère.'},echo:{name:'Écho offensif',trigger:'attack',text:'Une frappe supplémentaire réduite.'},
 mark:{name:'Marquage',trigger:'attack',text:'Cible exposée aux attaques alliées.'},expose:{name:'Vulnérabilité',trigger:'attack',text:'Amplifie les dégâts reçus.'},
 pierce:{name:'Percée',trigger:'attack',text:'Ignore une partie du bouclier.'},rupture:{name:'Brise-garde',trigger:'attack',text:'Détruit un bouclier ennemi.'},shatter:{name:'Fracture',trigger:'attack',text:'Brise-garde et exposition.'},
 silence:{name:'Silence',trigger:'active',text:'Neutralise une technique ennemie.'},purify:{name:'Purification',trigger:'active',text:'Retire les malus d’un allié.'},
 gravity:{name:'Gravité',trigger:'start',text:'Ralentit les adversaires.'},time_stop:{name:'Arrêt du temps',trigger:'active',text:'Gèle une attaque ennemie. Recharge : 4 rounds.'},
 execute:{name:'Exécution',trigger:'attack',text:'Dégâts majorés contre les cibles blessées.'},protect:{name:'Sauvetage',trigger:'hurt',text:'Réduit le prochain coup létal.'},
 poison_cloud:{name:'Nuage toxique',trigger:'start',text:'Poison diffus au groupe adverse.'},reap:{name:'Moisson',trigger:'attack',text:'Gain de puissance sur un KO.'}
};
const ROLE_OPS={DB:['burn','shield','double','haste','pierce','rally'],HXH:['stun','cloak','counter','mark','poison','haste'],NARUTO:['cloak','double','mark','shield','stun','rally'],ONEPIECE:['double','taunt','rupture','haste','mark','bleed'],JOJO:['time_stop','mark','stun','gravity','counter','heal'],BERSERK:['bleed','counter','execute','shield','taunt','reap']};
const canonicalOp=e=>{
  const op=String(e?.op||e?.keyword||e?.name||'').toLowerCase();
  const alias={cover:'shield',chorus:'heal',transfer:'shield',piercing:'pierce',venom:'poison',poisoning:'poison',crimson:'bleed',guard:'shield',rage:'rally',regenerate:'mend',revive:'protect',rebirth:'protect',enrage:'rally',rush:'haste',ambush:'cloak',stealth:'cloak',sacrifice:'protect',lightning:'stun',shock:'stun'};
  if(SKILLS[op])return op;
  for(const [key,val] of Object.entries(alias))if(op.includes(key))return val;
  if(op.includes('poison'))return 'poison';if(op.includes('heal'))return 'heal';
  if(op.includes('blood'))return 'bleed';if(op.includes('power'))return 'rally';
  return null;
};
function curatedOp(c){const n=(c.name+' '+(c.form||'')).toLowerCase();
 if(/pucci|dio|jotaro/.test(n))return ['time_stop','counter','mark'];
 if(/meruem|netero/.test(n))return ['execute','shield','rally'];
 if(/goku|vegeta|broly/.test(n))return ['double','burn','haste'];
 if(/killua/.test(n))return ['haste','stun','double'];
 if(/gon/.test(n))return ['execute','rally','shield'];
 if(/kurapika/.test(n))return ['stun','mark','protect'];
 if(/luffy/.test(n))return ['double','taunt','haste'];
 if(/nami/.test(n))return ['stun','slow','mark'];
 if(/sanji/.test(n))return ['burn','haste','double'];
 if(/zoro/.test(n))return ['bleed','execute','counter'];
 if(/naruto/.test(n))return ['double','rally','heal'];
 if(/sasuke|itachi/.test(n))return ['burn','cloak','stun'];
 if(/sakura|tsunade/.test(n))return ['heal','shield','rally'];
 if(/guts/.test(n))return ['bleed','counter','execute'];
 if(/griffith/.test(n))return ['rally','cloak','mark'];
 return ROLE_OPS[c.universe]||ROLE_OPS.DB;
}
function buildSkills(card,amount,isGear=false){const ordered=[];
 const source=(card.effects||[]).map(canonicalOp).filter(Boolean);
 const thematic=curatedOp(card),world=ROLE_OPS[card.universe]||ROLE_OPS.DB;
 // Prioritize explicitly described skills, then existing signature mechanics, then thematic abilities.
 for(const op of [...source,...thematic,...world])if(SKILLS[op]&&!ordered.includes(op))ordered.push(op);
 const pool=Object.keys(SKILLS),start=fnv(card.id)%pool.length;
 for(let k=0;ordered.length<amount&&k<pool.length;k++){const op=pool[(start+k)%pool.length];if(!ordered.includes(op))ordered.push(op);}
 return ordered.slice(0,amount).map((op,i)=>({id:card.id+':skill:'+i,op,name:SKILLS[op].name,trigger:SKILLS[op].trigger,text:SKILLS[op].text,origin:source.includes(op)?'SOURCE_CARD_EFFECT':'ADAPTED_GAMEPLAY',cooldown:SKILLS[op].trigger==='active'?op==='time_stop'?4:op==='stun'?3:2:0}));
}
function assignTiers(cards,score){const groups=new Map();for(const c of cards){const key=c.universe+(c.category?':'+c.category:'');if(!groups.has(key))groups.set(key,[]);groups.get(key).push(c);}
 const results=new Map();for(const group of groups.values()){
  const a=[...group].sort((x,y)=>score(x)-score(y)||x.id.localeCompare(y.id)),q=quotas(a.length);let at=0;
  RARITIES.forEach((rarity,i)=>{for(const card of a.slice(at,at+q[i]))results.set(card.id,rarity);at+=q[i];});
 }
 return results;}
let instance=null;
export function sevenCatalog(){if(instance)return instance;const raw=registry25(WORLDS);const allItems=[...raw.items,...RELICS25.map(r=>({...r,category:'relique',powerScore:r.tier*100,effects:r.params?[r.params]:[]}))];const heroTier=assignTiers(raw.heroes,h=>h.total??h.attack+h.maxHp+h.speed),itemTier=assignTiers(allItems,g=>g.powerScore||0);
 const heroes=raw.heroes.map(h=>{const r=heroTier.get(h.id),skills=buildSkills(h,r.effects);return {...h,rarity7:r.id,rarityDetail:r,cost:r.cost,battleSkills:skills,attack35:Math.max(3,Math.round(h.attack*.23)),hp35:Math.max(13,Math.round(h.maxHp*.18)),speed35:h.speed};});
 const items=allItems.map(g=>{const r=itemTier.get(g.id);return {...g,rarity7:r.id,rarityDetail:r,battleSkills:buildSkills(g,r.gearEffects,true)};});
 instance={heroes,items,byId:new Map(heroes.map(h=>[h.id,h])),byItem:new Map(items.map(g=>[g.id,g])),worlds:WORLDS};return instance;}
export const shortWorld=id=>({DB:'Dragon Ball',HXH:'Hunter × Hunter',NARUTO:'Naruto',ONEPIECE:'One Piece',JOJO:'JoJo',BERSERK:'Berserk'}[id]||id);
