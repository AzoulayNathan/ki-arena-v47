import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {registry25} from '../src/v25/catalog.js';
import {runArenaBattle} from '../src/v22/battle.js';
import {V27_KEYWORDS} from '../src/v25/design-v27.js';
import {V27_OPERATIONS} from '../src/v24/tactic-runtime.js';
import {LOCAL_ASSETS} from '../src/v19/asset-index.js';
import {battleCard22} from '../src/v22/adapter.js';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const worlds=['DB','HXH','NARUTO','ONEPIECE','JOJO','BERSERK'];
const r=registry25(worlds);
const cc={common:1,uncommon:1,rare:2,super_rare:3,epic:4,legendary:5,divine:6};
const gc={common:1,uncommon:1,rare:2,super_rare:2,epic:3,legendary:3,divine:4};
const ids=new Set([...r.heroes,...r.items].map(c=>c.id));
const q=(n)=>{const shares=[.33,.27,.21,.15,.04],exact=shares.map(x=>x*n),out=exact.map(Math.floor),order=[0,1,2,3,4].sort((a,b)=>exact[b]-out[b]-(exact[a]-out[a])||a-b);const missing=n-out.reduce((a,b)=>a+b,0);for(let i=0;i<missing;i++)out[order[i]]++;return out};

test('V27 complète: six univers, fiches et équipements du V25 + fruits',()=>{
 assert.equal(r.heroes.length,3136);
 assert.equal(r.items.length,1415);
 assert.equal(r.items.filter(x=>x.isDevilFruit).length,151);
 assert.equal(ids.size,r.heroes.length+r.items.length);
 for(const c of r.heroes){assert.equal(c.effects.length,cc[c.rarity7],c.id);assert.ok(c.effects.every(e=>e.description&&e.op),c.id);}
 for(const c of r.items){assert.equal(c.effects.length,gc[c.rarity7],c.id);assert.ok(c.effects.every(e=>e.description&&e.op),c.id);}
});
test('Quotas exacts 33/27/21/15/4 par univers et catégorie équipements',()=>{
 for(const world of worlds)for(const category of ['arme','armure','outil','consommable']){
  const arr=r.items.filter(x=>x.universe===world&&x.category===category);
  const want=q(arr.length),got=['common','uncommon','rare','epic','legendary'].map(t=>arr.filter(x=>x.rarity===t).length);
  assert.deepEqual(got,want,world+':'+category);
 }
});
test('Tous les nouveaux mots clés possèdent une mécanique exécutable',()=>{
 assert.ok(V27_KEYWORDS.length>=35);
 const known=new Set([...V27_OPERATIONS]);
 assert.equal(r.heroes.flatMap(x=>x.effects).filter(e=>!known.has(e.op)&&!['ward','cover','bastion','mend','aid','chorus','purify','rupture','burn','expose','weaken','slow','rally','haste','provoke','mark','retaliate','leech','pierce','silence','echo','transfer','drain','inspire'].includes(e.op)).length,0);
});
test('Images originales et Fruits du Démon : assets intégrés réels',()=>{
 const fruits=r.items.filter(x=>x.isDevilFruit);assert.equal(new Set(fruits.map(x=>x.name)).size,fruits.length);
 for(const c of fruits){assert.ok(LOCAL_ASSETS.has(c.image),c.id);assert.ok(fs.existsSync(path.join(root,c.image)),c.image);}
 for(const n of ['guts-black-swordsman','guts-berserker-armor','griffith-hawk','femto','jotaro-star-platinum','jolyne-stone-free','pucci-whitesnake','pucci-made-in-heaven','goku-child','goku-kaioken','luffy-gear4','luffy-gear5']){
  const f='assets/v27/portraits/'+n+'.webp';assert.ok(LOCAL_ASSETS.has(f));assert.ok(fs.existsSync(path.join(root,f)));
 }
});
test('Capacités signatures basées sur les personnages et formes',()=>{
 const checks=[['BERSERK','Guts','Armure du Berserker','Furie'],['JOJO','Jolyne Cujoh','Stone Free','Hémorragie'],['JOJO','Enrico Pucci','Made in Heaven','Gravité'],['ONEPIECE','Monkey D. Luffy','Gear 5','Rafale']];
 for(const [world,name,form,mechanic] of checks){const card=r.heroes.find(x=>x.universe===world&&x.name===name&&x.form.includes(form));assert.ok(card,name+form);assert.ok(card.effects.some(e=>e.description.includes(mechanic)||e.name.includes(mechanic)||({'Furie':'fury','Hémorragie':'bleed','Gravité':'gravity','Rafale':'barrage'})[mechanic]===e.op),card.id);}
});
test('L’adaptateur du mode V25 utilise le nouveau pool et les équipements réels',()=>{
 const h=r.heroes.find(x=>x.universe==='ONEPIECE'&&x.name==='Monkey D. Luffy');const fruit=r.items.find(x=>x.isDevilFruit&&x.name==='Bara Bara no Mi');
 const run={worlds:['ONEPIECE'],statsMode:'raw',catalogVersion:25,tacticsVersion:24,relics:[],activeRelics:[],units:[],phase:'prepare'};
 const card=battleCard22(run,{cardId:h.id,attack:h.attack,maxHp:h.maxHp,speed:h.speed,preparationEffects:[]},false,()=>[fruit]);
 assert.ok(card.effects.some(e=>e.name.includes('Bara Bara no Mi')));
 assert.ok(card.effects.filter(e=>e.type==='tactic24').length>0);
});
test('30 combats automatiques, événements cohérents et attaques sur vivants uniquement',()=>{
 for(let i=0;i<30;i++){
  const a=r.heroes.filter(x=>x.universe===worlds[i%6]);const b=r.heroes.filter(x=>x.universe===worlds[(i+2)%6]);
  const A=Array.from({length:3},(_,j)=>a[(i*47+j*33)%a.length]),B=Array.from({length:3},(_,j)=>b[(i*59+j*39)%b.length]);
  const out=runArenaBattle(A,B,{seed:'v27-'+i,maxRounds:14});assert.ok(['A','B','draw'].includes(out.winner));
  assert.ok(out.rounds<=14);
  for(const e of out.events){if(e.type==='attack'){const target=e.units.find(x=>x.uid===e.target);assert.ok(target?.alive,'attaque sur un personnage KO');}}
  assert.ok(out.final.every(f=>f.hp>=0&&f.hp<=f.maxHp));
 }
});
test('Ciblage aléatoire impartial, sans privilège de première ligne',()=>{
 const hero=id=>({id:'T:'+id,name:id,form:'Base',rarity:'common',attack:1,maxHp:10000,speed:id==='A'?200:1,effects:[],catalogVersion:25});
 const targets=['B1','B2','B3'].map(hero),counts=new Map(targets.map(c=>[c.name,0]));
 for(let i=0;i<180;i++){
  const out=runArenaBattle([hero('A')],targets,{seed:'target-check-'+i,maxRounds:1});
  const ev=out.events.find(x=>x.type==='attack'&&x.actor==='A-0');
  const name=ev.units.find(x=>x.uid===ev.target).name;counts.set(name,counts.get(name)+1);
 }
 for(const [n,v] of counts)assert.ok(v>25&&v<95,`${n} ciblé ${v} fois`);
});
test('Camouflage exclut les ennemis visibles quand une cible reste disponible',()=>{
 const hero=(id,speed,effects=[])=>({id,name:id,form:'Base',rarity:'common',attack:50,maxHp:2000,speed,effects,catalogVersion:25});
 const stealth={type:'tactic24',key:'veil',op:'veil',trigger:'opening',limit:1,name:'Voile',description:'Camouflage',origin:'V27_GAMEPLAY_ADAPTATION'};
 for(let i=0;i<6;i++){
  const out=runArenaBattle([hero('A',200)],[hero('B1',1,[stealth]),hero('B2',2)],{seed:'veil-'+i,maxRounds:1});
  const ev=out.events.find(e=>e.type==='attack'&&e.actor==='A-0');assert.equal(ev.target,'B-1');
 }
});
