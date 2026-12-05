
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import {PROFILES,OPS,profile,delayFor} from '../src/v50/profiles.js';
import {drawFrame,atmosphere,stateEffects} from '../src/v50/visual.js';
import {OPERATIONS} from '../src/v24/tactics.js';
import {V27_OPERATIONS} from '../src/v24/tactic-runtime.js';
import * as E from '../src/v40/engine.js';
import {relicCardEffects36} from '../src/v36/relic-effects.js';
const digest=x=>crypto.createHash('sha256').update(x).digest('hex');
test('Every real tactic operation has a supported presentation family',()=>{
 for(const id of [...OPERATIONS.map(x=>x.id),...V27_OPERATIONS])assert.ok(PROFILES[OPS[id]],id);
 const c=E.all();let count=0;
 for(const h of [...c.heroes,...c.items,...c.relics])for(const e of h.effects|| (h.params?relicCardEffects36(h):[])){
  if(e.op){assert.ok(PROFILES[OPS[e.op]],`${h.id} ${e.op}`);count++;}
 }
 assert.ok(count>10000,count);
});
test('55 effects have distinct canvas command traces, no missing draw branch',()=>{
 const traces=new Set();
 for(const [family,[title,color,duration]] of Object.entries(PROFILES)){
 const commands=[];
 const ctx=new Proxy({},{
 get(o,k){if(k==='createRadialGradient')return (...a)=>{commands.push([k,...a]);return {addColorStop(...x){commands.push(['stop',...x])}}};return (...a)=>{commands.push([k,...a]);for(const x of a)if(typeof x==='number')assert.ok(Number.isFinite(x),family)}},
 set(o,k,v){if(typeof v==='number')assert.ok(Number.isFinite(v),family);commands.push([k,v]);return true}
 });
 for(const t of [.18,.43,.69,.88])drawFrame(ctx,{family,title,color,duration,seed:123,rank:3}, {x:130,y:230},{x:620,y:250},t,1);
 assert.ok(commands.length>20,family);const h=digest(JSON.stringify(commands));assert.ok(!traces.has(h),family);traces.add(h);
 }
 assert.equal(traces.size,55);
});
test('All 165 sound files exist, are PCM and distinct; 19 OGG loops exist',()=>{
 const hashes=new Set();for(const f of Object.keys(PROFILES))for(let v=0;v<3;v++){
 const b=fs.readFileSync(`assets/v50/audio/${f}-${v}.wav`);assert.equal(b.toString('ascii',0,4),'RIFF');assert.equal(b.toString('ascii',8,12),'WAVE');assert.ok(b.length>4000);const h=digest(b);assert.ok(!hashes.has(h),f);hashes.add(h)}
 for(const n of ['menu','map','rest','event','combat0','combat1','combat2','combat3','combat4','combat5','boss','victory','defeat',...Array.from({length:6},(_,i)=>'@'+i)]){
 const b=fs.readFileSync(`assets/v50/audio/${n.startsWith('@')?'ambience-'+n.slice(1):'music-'+n}.ogg`);assert.equal(b.toString('ascii',0,4),'OggS');assert.ok(b.length>10000);
 }
});
test('Mechanics remain semantically readable, speed does not alter event data',()=>{
 for(const [e,f] of [[{type:'status',tactic:'chain_jail'},'chain'],[{type:'status',tactic:'gravity'},'gravity'],[{type:'status',tactic:'poison'},'poison'],[{type:'heal',tactic:'siphon'},'heal'],[{type:'ko'},'ko'],[{type:'hit',message:'Kamehameha'},'beam'],[{type:'skill_hit',tactic:'barrage'},'multi'],[{type:'status',tactic:'thread_bind'},'thread']]){
 const p=profile(e);assert.equal(p.family,f);assert.ok(delayFor(p,1)>delayFor(p,2));assert.ok(delayFor(p,8)>=130)
 }
 assert.equal(profile({type:'skill_hit',effect:'unit:g0:gear:one',tactic:'pierce'}).weapon,true)
});
test('Real battles from every universe have valid profiles, do not mutate events',()=>{
 let events=0,types=new Set();
 for(const world of E.WORLDS){const c=E.catalog([world]),pool=c.heroes.filter(h=>['rare','super_rare','epic','legendary','divine'].includes(h.rarity));
 for(let k=0;k<8;k++){const a=pool.slice(k*5,k*5+5),b=pool.slice(-5-k*5,pool.length-k*5);const battle=E.battleTeams(a,b,'v50'+world+k);
 for(const e of battle.events){const before=JSON.stringify(e);const h=c.byId.get(e.units?.find(x=>x.uid===e.actor)?.cardId);const p=profile(e,h);assert.ok(PROFILES[p.family]);assert.equal(JSON.stringify(e),before);types.add(p.family);events++}
 }}
 assert.ok(events>1000);assert.ok(types.size>15);console.log('Real replay events:',events,'presentation families used:',types.size)
});
test('Six environment layers and state transitions',()=>{
 assert.equal(new Set(Array.from({length:6},(_,i)=>atmosphere(i))).size,6);
 const classes=new Set(),el={classList:{toggle(k,v){if(v)classes.add(k);else classes.delete(k)}}};
 stateEffects(el,{alive:true,hp:20,maxHp:100,shield:5,statuses:[{type:'t27_bleed'},{type:'t24_silence'}]});for(const c of ['fx50-wounded','fx50-shielded','fx50-bleed','fx50-silenced'])assert.ok(classes.has(c));
 stateEffects(el,{alive:false,hp:0,maxHp:100,shield:0,statuses:[]});assert.equal(classes.size,0);
});
