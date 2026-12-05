import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import {registry25,WORLDS25} from '../src/v25/catalog.js';
import {runArenaBattle} from '../src/v22/battle.js';
import {V27_OPERATIONS} from '../src/v24/tactic-runtime.js';
import {NEW_MECHANICS28,SIGNATURE_RULES_V28,V28_KEYWORDS} from '../src/v28/effects.js';
import {ANCHORS_V28} from '../src/v28/power.js';
const reg=registry25(WORLDS25),ct={common:1,uncommon:1,rare:2,super_rare:3,epic:4,legendary:5,divine:6},eq={common:1,uncommon:1,rare:2,super_rare:2,epic:3,legendary:3,divine:4};
const get=(world,name,contains)=>reg.heroes.find(x=>x.universe===world&&x.name===name&&x.form.toLowerCase().includes(contains.toLowerCase()));
function quota(n){const shares=[.33,.27,.21,.15,.04],arr=shares.map(x=>x*n),q=arr.map(Math.floor),order=[0,1,2,3,4].sort((i,j)=>(arr[j]-q[j])-(arr[i]-q[i])||i-j);const missing=n-q.reduce((a,b)=>a+b,0);for(let k=0;k<missing;k++)q[order[k]]++;return q;}
test('V28: 6 univers, rareté et effets stricts',()=>{
 assert.equal(reg.heroes.length,3136);assert.equal(reg.items.length,1415);
 assert.ok(SIGNATURE_RULES_V28>150);assert.ok(ANCHORS_V28>160);assert.ok(V28_KEYWORDS.length>=60);
 assert.equal(new Set([...reg.heroes,...reg.items].map(x=>x.id)).size,4551);
 for(const c of reg.heroes){assert.equal(c.effects.length,ct[c.rarity7],c.id);assert.equal(c.total,c.attack+c.maxHp+c.speed);assert.ok(c.effects.every(e=>e.type==='tactic24'&&e.op&&e.description&&e.trigger!=='on_play'))}
 for(const c of reg.items){assert.equal(c.effects.length,eq[c.rarity7],c.id);assert.ok(c.effects.every(e=>e.op&&e.description))}
 for(const w of WORLDS25){const heroes=reg.heroes.filter(c=>c.universe===w);assert.deepEqual(['common','uncommon','rare','epic','legendary'].map(x=>heroes.filter(c=>c.rarity===x).length),quota(heroes.length),w);assert.equal(Math.max(...heroes.map(c=>c.total)),1750);}
});
test('Power scaling: Goku, Law, Kid, Meruem, Guts, Pucci et Kaguya',()=>{
 for(const [a,b] of [
  [get('DB','Goku','Ultra Instinct · maîtrisé'),get('DB','Goku','Blue · Kaioken')],
  [get('DB','Goku','Blue · Kaioken'),get('DB','Goku','Adulte · Kaioken')],
  [get('ONEPIECE','Trafalgar D. Water Law','Éveil'),get('ONEPIECE','Trafalgar D. Water Law','Base')],
  [get('ONEPIECE','Eustass Kid','Éveil'),get('ONEPIECE','Eustass Kid','Base')],
  [get('HXH','Meruem','Après Rose'),get('HXH','Meruem','Roi des fourmis')],
  [get('HXH','Meruem','Après Rose'),get('HXH','Neferpitou','Base')],
  [get('BERSERK','Guts','Armure guidée'),get('BERSERK','Guts','Armure du Berserker')],
  [get('JOJO','Enrico Pucci','Made in Heaven'),get('JOJO','Enrico Pucci','C-Moon')],
  [get('NARUTO','Kaguya Ōtsutsuki','Base'),get('NARUTO','Itachi Uchiha','Base')]
 ]){assert.ok(a&&b,`Missing ${a?.name||'?'}:${b?.name||'?'}`);assert.ok(a.total>b.total,`${a.form} (${a.total}) <= ${b.form} (${b.total})`);}
});
test('Original art: nine exact-form overrides found, no file missing',()=>{
 const images=reg.heroes.filter(x=>x.portrait.startsWith('assets/v28/portraits/'));
 assert.equal(images.length,9,images.map(x=>x.name+' '+x.form));for(const x of images)assert.ok(fs.statSync(path.join(process.cwd(),x.portrait)).size>12000,x.id);
});
test('Shared and signature mechanics coexist with non-duplicate slots',()=>{
 const byWorld=Object.fromEntries(WORLDS25.map(w=>[w,reg.heroes.filter(x=>x.universe===w&&x.effects.some(e=>e.origin==='V28_GAMEPLAY_CANON_INFORMED')).length]));
 for(const [w,n] of Object.entries(byWorld))assert.ok(n>=15,`${w} has only ${n} signature cards`);
 for(const h of reg.heroes)assert.equal(new Set(h.effects.map(x=>x.op)).size,h.effects.length,h.id);
 const ops=new Set(reg.heroes.flatMap(x=>x.effects).map(x=>x.op));assert.ok([...Object.keys(NEW_MECHANICS28)].filter(x=>ops.has(x)).length>=14);
 for(const op of ops)assert.ok(V27_OPERATIONS.has(op)||V28_KEYWORDS.some(x=>x.id===op),op);
});
test('Nouveaux effets : actions réelles, combat automatique fini, sans KO ciblé',()=>{
 const samples=[['DB','Goku','Ultra Instinct · maîtrisé'],['HXH','Meruem','Après Rose'],['NARUTO','Sasuke Uchiha','Rinnegan'],['ONEPIECE','Monkey D. Luffy','Gear 5'],['JOJO','Enrico Pucci','Made in Heaven'],['BERSERK','Guts','Armure guidée']].map(([w,n,f])=>get(w,n,f));
 assert.ok(samples.every(Boolean));
 for(let i=0;i<120;i++){const j=i%6,teamA=[samples[j],samples[(j+1)%6],samples[(j+3)%6]],teamB=[samples[(j+2)%6],samples[(j+4)%6],samples[(j+5)%6]];
  const out=runArenaBattle(teamA,teamB,{seed:'v28-'+i,maxRounds:14});assert.ok(out.rounds<=14);assert.ok(out.stats.some(x=>x.usedEffects.length>0));
  for(const ev of out.events.filter(x=>x.type==='attack')){const t=ev.units.find(x=>x.uid===ev.target);assert.ok(t?.alive,'attaque sur personnage KO');}
 }
});
