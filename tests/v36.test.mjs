import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {registry25,WORLDS25,RARITIES7,SHARES7,SLOTS7,GEAR_SLOTS7} from '../src/v25/catalog.js';
import {RELICS25} from '../src/v25/relics.js';
import {relicCardEffects36,relicSupportEffects36} from '../src/v36/relic-effects.js';
import {V27_OPERATIONS} from '../src/v24/tactic-runtime.js';
import {OPERATIONS} from '../src/v24/tactics.js';
import {EQUIPMENT_ART_V30} from '../src/v30/equipment-art.js';
import {PACK_RARITIES,rarityForRoll} from '../src/v19/collection-rewards.js';
import {runArenaBattle} from '../src/v22/battle.js';
import {draftMarkup36} from '../src/v36/draft.js';
import {MODES,artForMode,modesMarkup} from '../src/v17/mode-carousel.js';
import {packArt} from '../src/v15/theme.js';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const exists=p=>fs.existsSync(path.join(root,p));
const reg=registry25(WORLDS25,'raw');
const q=n=>{const values=SHARES7.map(x=>n*x/100),rounded=values.map(Math.floor),left=n-rounded.reduce((a,b)=>a+b,0),rank=[...values.keys()].sort((a,b)=>(values[b]-rounded[b])-(values[a]-rounded[a])||a-b);for(let i=0;i<left;i++)rounded[rank[i]]++;return rounded;};

test('V36 / 4867 cartes, 7 raretés sur les six univers et les reliques',()=>{
 assert.equal(reg.heroes.length,3136);assert.equal(reg.items.length,1415);assert.equal(RELICS25.length,316);
 assert.equal(new Set([...reg.heroes,...reg.items,...RELICS25].map(x=>x.id)).size,4867);
 for(const world of WORLDS25){
  const heroes=reg.heroes.filter(h=>h.universe===world);
  assert.deepEqual(RARITIES7.map(r=>heroes.filter(h=>h.rarity7===r).length),q(heroes.length),'heroes '+world);
  for(const category of ['arme','armure','outil','consommable']){
   const a=reg.items.filter(g=>g.universe===world&&g.category===category);
   assert.deepEqual(RARITIES7.map(r=>a.filter(g=>g.rarity7===r).length),q(a.length),world+':'+category);
  }
  const relics=RELICS25.filter(x=>x.universe===world);
  assert.deepEqual(RARITIES7.map(r=>relics.filter(g=>g.rarity7===r).length),q(relics.length),'relic '+world);
 }
});
test('V36 / 0-6 effets recrues, 1-4 équipements, opérations exécutables et identités stables',()=>{
 const known=new Set([...V27_OPERATIONS,...OPERATIONS.map(x=>x.id)]);
 const missing=new Set();
 for(const c of reg.heroes){const n=SLOTS7[RARITIES7.indexOf(c.rarity7)];assert.equal(c.effects.length,n,c.id);for(const e of c.effects){assert.equal(e.type,'tactic24',c.id);if(!known.has(e.op))missing.add(e.op);assert.ok(e.description&&e.name&&e.trigger!=='on_play',c.id);}}
 for(const c of reg.items){const n=GEAR_SLOTS7[RARITIES7.indexOf(c.rarity7)];assert.equal(c.effects.length,n,c.id);for(const e of c.effects){assert.equal(e.type,'tactic24',c.id);if(!known.has(e.op))missing.add(e.op);}}
 assert.deepEqual([...missing],[]);
});
test('V36 / reliques 7 raretés : capacité native et 0 à 3 tactiques additionnelles',()=>{
 const known=new Set([...V27_OPERATIONS,...OPERATIONS.map(x=>x.id)]);
 for(const c of RELICS25){
  const expected=GEAR_SLOTS7[RARITIES7.indexOf(c.rarity7)];
  const all=relicCardEffects36(c),additional=relicSupportEffects36(c);
  assert.equal(all.length,expected,c.id);
  assert.equal(additional.length,expected-1,c.id);
  assert.equal(all[0].origin,'RELIC_BASE_ABILITY',c.id);
  for(const effect of additional){assert.equal(effect.type,'tactic24',c.id);assert.ok(known.has(effect.op),c.id+':'+effect.op);}
 }
});
test('V36 / les signatures des transformations majeures sont conservées',()=>{
 const wanted=[['DB','goku-ultra-instinct-maitrise','fate_rewrite'],['HXH','meruem-apres-rose','time_accel'],['JOJO','pucci-made-in-heaven','time_accel'],['JOJO','giorno-giovanna-gold-experience-requiem','fate_rewrite']];
 for(const [w,search,op] of wanted){const c=reg.heroes.find(h=>h.universe===w&&h.id.includes(search));assert.ok(c,w+search);assert.ok(c.effects.some(e=>e.op===op),c.id);assert.equal(c.rarity7,'divine',c.id);}
});
test('V36 / packs : 7 ratios indépendants, 6 couples illustrations existants et distincts',()=>{
 assert.deepEqual(PACK_RARITIES.map(x=>x[1]),SHARES7);
 for(let x=0;x<100;x++)assert.ok(RARITIES7.includes(rarityForRoll(x)));
 for(const w of WORLDS25){const art=packArt(w);assert.ok(exists(art.closed),w);assert.ok(exists(art.open),w);assert.notDeepEqual(fs.readFileSync(path.join(root,art.closed)),fs.readFileSync(path.join(root,art.open)),w);}
});
test('V36 / hub des 16 modes, boutons et filtres et art réels',()=>{
 assert.equal(MODES.length,16);
 globalThis.document??={baseURI:'http://localhost:4173/',addEventListener(){}};
 const html=modesMarkup('DB',{});
 assert.equal((html.match(/class="v31-mode v36-mode"/g)||[]).length,16);
 for(const kind of ['all','solo','amis','arcade','collection'])assert.match(html,new RegExp('data-v31-filter="'+kind+'"'));
 for(const action of ['setup','mini','party','extra','collection','arcade']){if(action==='extra')assert.match(html,/data-v15-game="open"/);else assert.ok(html.includes('data-a="'+action+'"'),action);}
 for(const m of MODES)assert.ok(exists(artForMode(m[0],m[6],'DB')),m[0]);
});
test('V36 / draft : trois choix actifs et inspection des vraies cartes',()=>{
 const c=registry25(['DB']);const heroes=c.heroes.filter(x=>x.rarity7==='rare').slice(0,3);
 const run={step:0,units:[],items:[],offers:heroes.map(x=>({token:x.id,id:x.id,revealed:true,disabled:false}))};
 const html=draftMarkup36({run,c,hud:'',fighter:h=>`<span data-hero="${h.id}"></span>`,gearCard:h=>`<span>${h.name}</span>`,btn:()=>''});
 assert.equal((html.match(/class="v36-draft-choice rarity7-/g)||[]).length,3);
 assert.equal((html.match(/data-a="draft"/g)||[]).length,3);
 assert.match(html,/data-a="inspect"/);
 for(const h of heroes)assert.ok(html.includes(h.name),h.id);
});
test('V36 / toutes les illustrations techniques sont sur le disque : héros, objets, reliques',()=>{
 for(const h of reg.heroes)assert.ok(exists(h.portrait),h.id+' '+h.portrait);
 for(const g of reg.items)assert.ok(exists(EQUIPMENT_ART_V30[g.id]),g.id);
 for(const r of RELICS25)assert.ok(exists(r.asset),r.id+' '+r.asset);
});
test('V36 / combats automatiques de régression sans attaque sur personnage KO',()=>{
 const elites=WORLDS25.map(w=>reg.heroes.filter(h=>h.universe===w&&h.rarity7==='divine')[0]);
 for(let i=0;i<80;i++){
  const a=[elites[i%6],elites[(i+1)%6],elites[(i+2)%6]],b=[elites[(i+3)%6],elites[(i+4)%6],elites[(i+5)%6]];
  const fight=runArenaBattle(a,b,{seed:'V36-REGRESSION-'+i,maxRounds:18});
  assert.ok(fight.rounds>=1&&fight.rounds<=18);
  for(const ev of fight.events.filter(x=>x.type==='attack'))assert.ok(ev.units.find(x=>x.uid===ev.target)?.alive,'KO targeted');
 }
});
