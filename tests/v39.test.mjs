import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {registry25,WORLDS25,RARITIES7,SLOTS7,GEAR_SLOTS7} from '../src/v25/catalog.js';
import {RELICS25} from '../src/v25/relics.js';
import {relicCardEffects36} from '../src/v36/relic-effects.js';
import {createRun25} from '../src/v25/new-run.js';
import {ensureDraft} from '../src/v20/engine.js';
import {draftMarkup22,offerFace} from '../src/v22/views.js';
import {tryEvolveUnit,applyCombatProgression22} from '../src/v22/evolutions.js';
import {battleCard22} from '../src/v22/adapter.js';
import {cardMarkup21} from '../src/v21/cards.js';

const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const read=f=>fs.readFileSync(path.join(ROOT,f),'utf8');
globalThis.document??={baseURI:'http://kiarena.invalid/',addEventListener(){}};
const c=registry25(WORLDS25);

test('V39 : 4867 cartes, 7 raretés, 1 effet mineur pour chaque commune, quotas du catalogue',()=>{
 assert.equal(c.heroes.length,3136);
 assert.equal(c.items.length,1415);
 assert.equal(RELICS25.length,316);
 assert.equal(c.heroes.length+c.items.length+RELICS25.length,4867);
 assert.deepEqual(SLOTS7,[1,1,2,3,4,5,6]);
 assert.deepEqual(GEAR_SLOTS7,[1,1,2,2,3,3,4]);
 for(const h of c.heroes){const i=RARITIES7.indexOf(h.rarity7);assert.ok(i>=0,h.id);assert.equal(h.effects.length,SLOTS7[i],h.id);if(h.rarity7==='common'){assert.ok(h.effects[0].strength<1,h.id);assert.equal(h.effects[0].origin,'V39_COMMON_MINOR');}}
 for(const g of c.items){const i=RARITIES7.indexOf(g.rarity7);assert.equal(g.effects.length,GEAR_SLOTS7[i],g.id);}
 for(const a of RELICS25){const i=RARITIES7.indexOf(a.rarity7);assert.equal(relicCardEffects36(a).length,GEAR_SLOTS7[i]);}
 const tact=read('src/v24/tactic-runtime.js');assert.match(tact,/Math\.max\(\.4,Math\.min\(1\.25,e\.strength\?\?1\)\)/);
});

test('V39 : cartes noires, blanches, spéciales et FX distincts, texte minimal',()=>{
 const epic=c.heroes.find(h=>h.rarity7==='epic');const legendary=c.heroes.find(h=>h.rarity7==='legendary');
 for(const finish of ['black','white','gold']){const markup=cardMarkup21(epic,{skin:finish});assert.match(markup,new RegExp('finish-'+finish));assert.match(markup,/rarity7-epic/);assert.match(markup,/v21-card-art/);}
 assert.match(cardMarkup21(legendary,{skin:'gold'}),/SP \+10 %/);
 const css=read('src/v39/refonte.css');for(const r of RARITIES7)assert.ok(css.includes('rarity7-'+r),r);
 for(const f of ['finish-white','finish-black','finish-gold'])assert.ok(css.includes(f),f);
 for(const fx of ['v39-ember-border','v39-gold-breathe','v39-ivory-breathe','v39-card-idle'])assert.ok(css.includes(fx),fx);
 assert.match(css,/v37-effect-count\{display:none!important\}/);
 assert.match(read('index.html'),/src\/v39\/refonte\.css"\/><\/head>/);
});

test('V39 : draft V25 sur un univers unique utilise les vraies images du bon catalogue',()=>{
 const r=createRun25(['DB']);ensureDraft(r);
 assert.equal(r.catalogVersion,25);assert.equal(r.offers.length,3);
 const html=draftMarkup22(r,'');
 assert.equal((html.match(/class="v22-draft-choice /g)||[]).length,3);
 const h=registry25(['DB']).byId.get(r.offers[0].id);assert.ok(h,'first offer must exist in the V25 pool');
 assert.ok(offerFace(r,r.offers[0]).includes('data-card-id="'+h.id+'"'));
 assert.match(offerFace(r,r.offers[0]),/v21-card-art/);
});

test('V39 : les récompenses et l’inventaire suivent le catalogue de la run',()=>{
 for(const f of ['src/v22/views.js','src/v23/views.js','src/v22/events.js','src/v20/autoplay.js','src/v20/roster.js']){
  const s=read(f);assert.doesNotMatch(s,/registry\(r\.worlds,r\.statsMode\)/,f);
 }
 assert.match(read('src/v19/ui.js'),/v39RevealQueue/);
 assert.match(read('src/v19/ui.js'),/setTimeout\(\(\)=>\{overlay\.classList\.add\('out'\)/);
 assert.match(read('src/v19/ui.js'),/reduced\(\)\?950:2300/);
});

test('V39 : leveling +10 % sans substitution entre personnages ni perte des stats',()=>{
 const cc=registry25(['DB']);const bulma=cc.heroes.find(h=>h.name==='Bulma');assert.ok(bulma);
 let u={uid:'u1',cardId:bulma.id,level:12,hp:bulma.maxHp,maxHp:bulma.maxHp,attack:bulma.attack,speed:bulma.speed,name:bulma.name};
 const r={worlds:['DB'],catalogVersion:25,statsMode:'raw',units:[u],dead:[]};
 assert.equal(tryEvolveUnit(r,u,cc),null,'Bulma cannot evolve into an unrelated character');
 const before={attack:u.attack,maxHp:u.maxHp,speed:u.speed};
 applyCombatProgression22(r,['u1']);
 assert.equal(u.level,5,'level capped at five');assert.equal(u.cardId,bulma.id);
 assert.ok(u.attack>=before.attack&&u.maxHp>=before.maxHp&&u.speed>=before.speed);
 const b=battleCard22(r,u,false,()=>[]);assert.equal(b.attack,u.attack);assert.equal(b.speed,u.speed);
 const testUnit={uid:'u3',cardId:bulma.id,name:bulma.name,level:1,wins:0,hp:bulma.maxHp,maxHp:bulma.maxHp,attack:bulma.attack,speed:bulma.speed};
 const rr={worlds:['DB'],catalogVersion:25,statsMode:'raw',units:[testUnit],dead:[]};
 for(let win=1;win<=20;win++){
  const result=applyCombatProgression22(rr,['u3']);
  assert.equal(testUnit.level,1+[2,5,9,14].filter(n=>win>=n).length,`win ${win}`);
  assert.ok(testUnit.level<=5);
  assert.equal(result.levelUps.length,[2,5,9,14].includes(win)?1:0);
 }
 const goku=cc.heroes.find(h=>h.id==='DB:db-goku-enfant-aventure');assert.ok(goku);
 const g={uid:'u2',cardId:goku.id,name:goku.name,level:2,hp:goku.maxHp,maxHp:goku.maxHp,attack:goku.attack,speed:goku.speed,finish:'black'};
 const s={worlds:['DB'],catalogVersion:25,statsMode:'raw',units:[g],dead:[]};
 const result=tryEvolveUnit(s,g,cc);
 if(result){assert.equal(cc.byId.get(g.cardId).person,goku.person);assert.ok(g.attack>=goku.attack);assert.ok(g.speed>=goku.speed);}
});

test('V39 : combat animé et carte Solo cliquable, animations non supprimées au style',()=>{
 const css=read('src/v39/refonte.css');const fx=read('src/v193/fx.js'),ui=read('src/v19/ui.js');
 assert.match(fx,/motion\(actor,/);assert.match(fx,/motion\(target,/);
 assert.match(css,/v39-card-idle/);assert.match(css,/\.a-node\.reachable/);
 assert.match(ui,/data-a="node" data-id/);assert.match(ui,/v39-node-label/);
 assert.match(ui,/draft-preview/);
});

test('V39 : difficulté croissante, draft complet puis rencontre automatique sans exception',async()=>{
 const {actBase,actBudget}=await import('../src/v20/difficulty.js');
 const {chooseDraft,availableNodes,enterNode,startCombat,completeCombat}=await import('../src/v20/engine.js');
 for(const N of [209,388,1577]){
  for(const kind of ['normal','elite','boss']){
   const scores=Array.from({length:6},(_,i)=>actBase(N,i,kind));
   assert.ok(scores.every((x,i)=>i===0||x>scores[i-1]),N+kind);
   assert.equal(actBudget(N,2,kind),5*actBase(N,2,kind));
  }
  assert.ok(actBase(N,0,'boss')>actBase(N,0,'elite'));
  assert.ok(actBase(N,0,'elite')>actBase(N,0,'normal'));
 }
 const run=createRun25(['DB','NARUTO']);ensureDraft(run);
 for(let pick=0;pick<7;pick++){
  assert.equal(run.phase,'draft');
  const offer=run.offers.find(x=>!x.disabled);assert.ok(offer);
  assert.equal(chooseDraft(run,offer.token),true);
  if(run.phase==='draft')ensureDraft(run);
 }
 assert.equal(run.units.length,5);assert.equal(run.items.length,2);assert.equal(run.phase,'map');
 const nodes=availableNodes(run);assert.ok(nodes.length);
 assert.equal(enterNode(run,nodes[0]),true);
 if(run.phase==='prepare'){
  assert.equal(startCombat(run),true);
  assert.ok(run.combat.result.events.length>0);
  assert.ok(run.combat.result.rounds<=30);
  assert.equal(completeCombat(run),true);
  assert.ok(['reward','end'].includes(run.phase));
 }
});
