import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync, existsSync, statSync} from 'node:fs';
import {EQUIPMENT_ART_V30} from '../src/v30/equipment-art.js';
import {registry25, WORLDS25} from '../src/v25/catalog.js';
import {ART_V30} from '../src/v30/art.js';
const f=x=>new URL('../'+x,import.meta.url);
test('ULTIMATE: 6 nouveaux décors WebP et CSS réellement inclus',()=>{
 for(const world of ['db','hxh','naruto','onepiece','jojo','berserk']){
   const img='assets/ultimate/'+world+'-realm.webp';
   assert.ok(existsSync(f(img)),img);assert.ok(statSync(f(img)).size>10000,img);
 }
 const html=readFileSync(f('index.html'),'utf8');
 assert.match(html,/src\/v30-ultimate\/visual\.css/);
 // Versioned label upgraded by V31 without removing the older visual layer.
 assert.match(html,/V(?:36|37|38|39) · Manga Arcade/);
 const style=readFileSync(f('src/v30-ultimate/visual.css'),'utf8');
 assert.ok(style.includes('.a-map-scene'));
 assert.ok(style.includes('.v16-mode'));
});
test('ULTIMATE: 3 136 personnages, 1 415 objets et images référencées existantes',()=>{
 const r=registry25(WORLDS25);
 assert.equal(r.heroes.length,3136);assert.equal(r.items.length,1415);
 for(const h of r.heroes) assert.ok(existsSync(f(h.portrait)),`Portrait absent: ${h.id}`);
 for(const i of r.items) assert.ok(existsSync(f(EQUIPMENT_ART_V30[i.id])),`Item absent: ${i.id}`);
 for(const p of Object.values(ART_V30)) assert.ok(existsSync(f(p)),`Correction absente: ${p}`);
});
test('ULTIMATE: chemins UI fixes et scripts de lancement',()=>{
 const mode=readFileSync(f('src/v17/mode-carousel.js'),'utf8');
 const launcher=readFileSync(f('LANCER_KI_ARENA_V31_WINDOWS.bat'),'utf8');
 assert.match(mode,/assets\/(?:ultimate|v33\/univers\/fonds)/);
 assert.match(launcher,/4173/);
 assert.ok(existsSync(f('src/v29/polish.css')));
});
