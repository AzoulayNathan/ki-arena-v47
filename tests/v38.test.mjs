import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {registry25,WORLDS25,RARITIES7,SLOTS7,GEAR_SLOTS7} from '../src/v25/catalog.js';
import {RELICS25} from '../src/v25/relics.js';
import {relicCardEffects36} from '../src/v36/relic-effects.js';
import {PACK_RARITIES} from '../src/v19/collection-rewards.js';
import {MODES,modesMarkup,artForMode} from '../src/v17/mode-carousel.js';
import {packArt} from '../src/v15/theme.js';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const read=f=>fs.readFileSync(path.join(root,f),'utf8');
const exists=f=>fs.existsSync(path.join(root,f));
const c=registry25(WORLDS25,'raw');

test('V38: le mode créateur est actif par défaut, avec possibilité de le désactiver',()=>{
 const s=read('src/v19/polish.js');
 assert.match(s,/function creatorUnlocked\(\).*getItem\('kiarena:v38:creator'\)!=='0'/);
 assert.match(s,/function lockCreator\(\).*setItem\('kiarena:v38:creator','0'\)/);
 assert.match(read('src/v19/ui.js'),/data-a="creator"|btn\('✦','creator'/);
});
test('V38: les sept raretés sont réellement portées par les 4867 cartes, effets conformes',()=>{
 assert.equal(c.heroes.length,3136);assert.equal(c.items.length,1415);assert.equal(RELICS25.length,316);
 assert.equal(c.heroes.length+c.items.length+RELICS25.length,4867);
 assert.equal(RARITIES7.length,7);
 for(const a of c.heroes){const idx=RARITIES7.indexOf(a.rarity7);assert.ok(idx>=0,a.id);assert.equal(a.effects.length,SLOTS7[idx],a.id);}
 for(const a of c.items){const idx=RARITIES7.indexOf(a.rarity7);assert.ok(idx>=0,a.id);assert.equal(a.effects.length,GEAR_SLOTS7[idx],a.id);}
 for(const a of RELICS25){const idx=RARITIES7.indexOf(a.rarity7);assert.ok(idx>=0,a.id);assert.equal(relicCardEffects36(a).length,GEAR_SLOTS7[idx],a.id);}
 assert.equal(PACK_RARITIES.length,7);
});
test('V38: style unique final, epic rouge/noir, divine ivoire, dimensions des cartes',()=>{
 const html=read('index.html');const css=read('src/v38/complete.css');
 assert.match(html,/src\/v38\/complete\.css/);
 assert.equal((html.match(/src\/v38\/complete\.css/g)||[]).length,1);
 assert.match(css,/rarity7-epic/);assert.match(css,/rarity7-divine/);
 assert.match(css,/#f[a-f0-9]{5}/i);
 assert.match(css,/v36-mode-content/);
 assert.match(css,/max-width:100%/);
 assert.match(css,/prefers-reduced-motion/);
});
test('V38: seize modes, filtres et boutons reliés aux actions et visuels',()=>{
 assert.equal(MODES.length,16);
 globalThis.document??={baseURI:'http://localhost:4388/',addEventListener(){}};
 const html=modesMarkup('DB',{});
 assert.equal((html.match(/class="v31-mode v36-mode"/g)||[]).length,16);
 for(const f of ['all','solo','amis','arcade','collection'])assert.ok(html.includes('data-v31-filter="'+f+'"'),f);
 for(const m of MODES)assert.ok(exists(artForMode(m[0],m[6],'DB')),m[0]);
 for(const act of ['setup','mini','party','collection','arcade'])assert.ok(html.includes(`data-a="${act}"`),act);
});
test('V38: les 6 univers ont des packs réellement distincts fermé/ouvert',()=>{
 for(const w of WORLDS25){const p=packArt(w);assert.ok(exists(p.closed)&&exists(p.open));assert.notDeepEqual(fs.readFileSync(path.join(root,p.closed)),fs.readFileSync(path.join(root,p.open)),w);}
});
test('V38: toutes les références d’images de cartes existent dans le bundle',async()=>{
 for(const a of c.heroes)assert.ok(exists(a.portrait),a.id);
 const art=await import('../src/v30/equipment-art.js');
 for(const a of c.items)assert.ok(exists(art.EQUIPMENT_ART_V30[a.id]),a.id);
 for(const a of RELICS25)assert.ok(exists(a.asset),a.id);
});
