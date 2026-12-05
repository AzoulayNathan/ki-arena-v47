import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,readFileSync} from 'node:fs';
import {registry25,WORLDS25} from '../src/v25/catalog.js';
import {ART_V30} from '../src/v30/art.js';
import {EQUIPMENT_ART_V30} from '../src/v30/equipment-art.js';
import {LOCAL_ASSETS} from '../src/v19/asset-index.js';
import {portraitArtCandidates,equipmentArtUrl,cardArtFallbackChain} from '../src/v19/media.js';
const dir=new URL('../',import.meta.url);
const exists=(path)=>existsSync(new URL('../'+path,import.meta.url));
const registry=registry25(WORLDS25);

test('V30: six univers et toutes les cartes préservées',()=>{
 assert.equal(registry.heroes.length,3136);
 assert.equal(registry.items.length,1415);
 assert.equal(new Set(registry.heroes.map(h=>h.id)).size,3136);
 assert.equal(new Set(registry.items.map(g=>g.id)).size,1415);
 assert.deepEqual(WORLDS25,['DB','HXH','NARUTO','ONEPIECE','JOJO','BERSERK']);
});
test('V30: 16 nouvelles illustrations exactes de formes, toutes réelles et distinctes',()=>{
 const paths=Object.values(ART_V30);
 assert.equal(paths.length,16);
 assert.equal(new Set(paths).size,16);
 for(const [id,path] of Object.entries(ART_V30)){
  assert.ok(exists(path),id);assert.ok(LOCAL_ASSETS.has(path),id);
  const h=registry.byId.get(id);assert.ok(h,id);assert.equal(h.portrait,path,id);
  assert.equal(h.portraitStatus,'ORIGINAL_ILLUSTRATION_V30',id);
  assert.equal(portraitArtCandidates(h)[0],path,id);
 }
});
test('V30: tous les personnages ont un portrait WebP sur disque',()=>{
 for(const h of registry.heroes){assert.ok(h.portrait.endsWith('.webp'),h.id);assert.ok(exists(h.portrait),h.id);}
});
test('V30: 1 415 équipements branchés sur des WebP et 151 Fruits du Démon',()=>{
 assert.equal(Object.keys(EQUIPMENT_ART_V30).length,registry.items.length);
 assert.equal(Object.keys(EQUIPMENT_ART_V30).filter(x=>x.startsWith('ONEPIECE:fruit-')).length,151);
 for(const item of registry.items){const path=EQUIPMENT_ART_V30[item.id];assert.ok(path,item.id);assert.ok(path.endsWith('.webp'),item.id);assert.ok(exists(path),item.id);assert.ok(LOCAL_ASSETS.has(path),item.id);}
});
test('V30: mise en cache et branding, styles V29 préservés',()=>{
 const index=readFileSync(new URL('../index.html',import.meta.url),'utf8');
 assert.match(index,/V(?:36|37|38|39) · Manga Arcade/); // Brand upgrades preserve V30 code
 assert.ok(index.includes('src/v29/polish.css'));
 assert.ok(exists('src/v30/art.js'));
 assert.ok(exists('src/v30/equipment-art.js'));
});
