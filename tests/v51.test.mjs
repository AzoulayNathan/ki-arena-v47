import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {finishFromRoll,normalizeFinish,FINISHES,finishMultiplier} from '../src/v51/editions.js';
import {cinemaCard,RANKS} from '../src/v47/cards.js';
import {ensureStarterPack,grantCreatorPacks,openPack,collectionState,pendingPacks} from '../src/v19/collection-rewards.js';
import {launchPack} from '../src/v51/packs.js';
import * as E from '../src/v40/engine.js';
const storage=()=>{const m=new Map;return {getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v)}};
test('Exactly 100/10/1 per 1000 rolls and two standard editions',()=>{
 const counts={};for(let i=0;i<1000;i++){const f=finishFromRoll(i);counts[f]=(counts[f]||0)+1}
 assert.deepEqual(counts,{infinite:1,ultimate:10,gold:100,black:445,white:444});
 assert.deepEqual(['black','white','special','ultimate','infini'].map(normalizeFinish),FINISHES);
 assert.deepEqual(FINISHES.map(f=>Math.round((finishMultiplier(f)-1)*100)),[0,0,10,20,30]);
});
test('35 frames exist; actual catalogue faces expose stats and every effect',()=>{
 const all=E.all();const hs=[...all.heroes,...all.items,...all.relics];
 assert.equal(hs.length,4788);
 for(const r of RANKS)for(const f of FINISHES){assert.ok(fs.existsSync(`assets/v51/frames/${r}-${f}.svg`));}
 for(const h of hs){const effects=h.effects||[];const face=cinemaCard(h,{finish:'infinite',art:h.portrait||'',effects});
 assert.ok(face.includes('material-infinite'));assert.ok(face.includes('data-stat="vit"'));assert.equal((face.match(/class="cin47-effect e-/g)||[]).length,effects.length);}
});
test('Pack rewards are already stored, idempotent and preserve Ultimate/Infini keys',()=>{
 const s=storage();const p=ensureStarterPack('DB',s);assert.equal(p.cards.length,5);
 const old=collectionState(s);old.claims[0].cards[0].finish='ultimate';old.claims[0].cards[1].finish='infinite';
 s.setItem('kiarena:personal-collection:v191',JSON.stringify(old));
 const got=openPack(p.id,s);assert.equal(got.opened,true);const before=collectionState(s);
 openPack(p.id,s);assert.deepEqual(collectionState(s),before);
 assert.ok(before.cards.some(c=>c.finish==='ultimate'));assert.ok(before.cards.some(c=>c.finish==='infinite'));
 assert.equal(pendingPacks(s).length,0);
 const packs=grantCreatorPacks(2,['DB','HXH'],s);assert.equal(packs.length,2);assert.ok(packs.every(x=>x.cards.length===5&&x.cards.every(c=>FINISHES.includes(c.finish))));
});
test('Edition bonuses affect instantiated units but not existing black/white values',()=>{
 const h=E.all().heroes[0];for(const f of FINISHES){const u=E.unit(h,f);
 assert.equal(u.attack,Math.round(h.attack*finishMultiplier(f)));assert.equal(u.maxHp,Math.round(h.maxHp*finishMultiplier(f)));assert.equal(u.speed,Math.round(h.speed*finishMultiplier(f)));}
});
function fakeDOM(){const nodes=new Map;const handlers={};const stage={style:{setProperty(){}},classList:{add(){}},setAttribute(){},remove(){this.removed=true},querySelector(s){if(!nodes.has(s))nodes.set(s,{style:{setProperty(){}},focus(){},addEventListener(k,f){handlers[k]=f},clientWidth:200,clientHeight:250});return nodes.get(s)},querySelectorAll(){return []}};const document={createElement(){return stage},body:{style:{overflow:''},append(){}},activeElement:null,addEventListener(k,f){handlers[k]=f},removeEventListener(k){delete handlers[k]}};return {document,stage,handlers};}
test('Opening: cut is a user action, callback only once; skip is immediate',async()=>{
 const d=fakeDOM();globalThis.document=d.document;let n=0,skip;
 const handle=launchPack({world:'DB',label:'DB',slug:'db',motion:false,done:x=>{n++;skip=x}});
 assert.equal(handle.state,'sealed');d.stage.querySelector('[data-cut]').onclick();
 assert.equal(handle.state,'cut');await new Promise(r=>setTimeout(r,60));assert.equal(n,1);assert.equal(skip,false);handle.finish(true);assert.equal(n,1);
 const d2=fakeDOM();globalThis.document=d2.document;n=0;
 const h2=launchPack({world:'DB',label:'DB',slug:'db',motion:false,done:x=>{n++;skip=x}});d2.stage.querySelector('[data-skip]').onclick();assert.equal(n,1);assert.equal(skip,true);assert.equal(h2.state,'done');assert.equal(d2.document.body.style.overflow,'');
 delete globalThis.document;
});
test('Opening: horizontal pointer gesture cuts the pack',async()=>{
 const d=fakeDOM();globalThis.document=d.document;let n=0;
 const h=launchPack({world:'DB',label:'DB',slug:'db',motion:false,done:()=>n++});d.handlers.pointerdown({pointerId:1,clientX:10,clientY:100});d.handlers.pointermove({pointerId:1,clientX:140,clientY:103});assert.equal(h.state,'cut');await new Promise(r=>setTimeout(r,60));assert.equal(n,1);delete globalThis.document;
});
