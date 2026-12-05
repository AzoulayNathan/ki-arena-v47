import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import crypto from 'node:crypto';
import {WORLD_HEROES,WORLD_LANDSCAPES} from '../src/v33/world-heroes.js';
import {navbarMarkup} from '../src/v33/navbar.js';
import {registry} from '../src/v25/ui-catalog.js';
import {MODES,artForMode} from '../src/v17/mode-carousel.js';
import {packArt} from '../src/v15/theme.js';
const base=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const text=p=>fs.readFileSync(path.join(base,p),'utf8');
const exists=p=>fs.existsSync(path.join(base,p));
const worlds=['DB','HXH','NARUTO','ONEPIECE','JOJO','BERSERK'];

test('V33: six real, named hero cards with valid image files and catalogue IDs',()=>{
 for(const w of worlds){
  const hero=WORLD_HEROES[w];assert.ok(hero,`hero missing: ${w}`);
  const found=registry([w]).byId.get(hero.id);
  assert.ok(found,`hero ID not in catalog: ${hero.id}`);
  assert.ok(found.name.toLowerCase().includes(hero.name.toLowerCase()),`${w} mismatched name`);
  assert.ok(exists(hero.portrait),`portrait missing: ${hero.portrait}`);
  assert.ok(fs.statSync(path.join(base,hero.portrait)).size>1000,`empty portrait: ${hero.portrait}`);
  assert.ok(exists(WORLD_LANDSCAPES[w]),`landscape missing: ${w}`);
 }
});

test('V33: navigation contains real actions and a functional modes trigger',()=>{
 const nav=navbarMarkup('home');
 for(const a of ['home','adventure','arcade','collection','party'])assert.ok(nav.includes(`data-a="${a}"`),a);
 assert.match(nav,/data-go-modes="1"/);
 assert.ok(nav.includes('aria-current="page"'));
 const ui=text('src/v19/ui.js');assert.match(ui,/navbarMarkup\(page\)/);
 assert.match(text('src/v33/navbar.js'),/scrollIntoView/);
 assert.match(nav,/data-v192="packs"/);
});

test('V33: world selection preserves six original checkbox actions, actual hero images',()=>{
 const ui=text('src/v19/ui.js'),pages=text('src/v17/pages.js');
 assert.match(ui,/function worldChecks\(\)/);
 assert.match(ui,/name="world"/);
 assert.match(ui,/v33-world-character/);
 assert.match(ui,/data-card-id/);
 assert.match(pages,/v33-world-choices/);
 assert.match(pages,/data-a/); // native original action buttons remain
 assert.ok(!text('src/v32/operation-v32.css').includes('assets/v33/screens/'));
});

test('V33: all mode background images really exist and no baked screen tile labels used',()=>{
 assert.equal(MODES.length,16);
 for(const [key,,title,,action,,role] of MODES){
  const art=artForMode(key,role,'JOJO');assert.ok(exists(art),`${key} => ${art}`);
  assert.ok(!art.includes('_visuel_avec_libelle'),`screenshot tile used for ${key}`);
  assert.ok(['setup','mini','party','arcade','extra','collection','pantheon'].includes(action));
 }
});

test('V33: six real booster pairs with distinct states, all present',()=>{
 const states=new Set();
 for(const w of worlds){
  const art=packArt(w),paths=[art.closed,art.open];
  for(const p of paths)assert.ok(exists(p),`${w}: ${p}`);
  const hashes=paths.map(p=>crypto.createHash('sha256').update(fs.readFileSync(path.join(base,p))).digest('hex'));
  assert.notEqual(hashes[0],hashes[1],`${w}: booster same for open and closed`);
  states.add(hashes[0]);
 }
 assert.equal(states.size,6);
});

test('V33: six new act backgrounds and four node artworks are connected',()=>{
 const ui=text('src/v19/ui.js');
 assert.ok(ui.includes("'assets/v33/solo/acts/'"));
 for(const slug of ['act-01-vallees','act-02-desert','act-03-archipel','act-04-monde-alien','act-05-citadelle-celeste','act-06-ruines-orages'])assert.ok(exists(`assets/v33/solo/acts/${slug}.webp`));
 for(const n of ['camp','crossroads','market','treasure'])assert.ok(exists(`assets/v33/solo/nodes/${n}.webp`));
});

test('V33: CSS and launcher are integrated, with no full-screen UI screenshot backgrounds',()=>{
 const index=text('index.html'),css=text('src/v33/overhaul.css');
 assert.ok(index.includes('src/v33/overhaul.css'));
 assert.match(index,/KI ARENA V(?:36|37|38|39)/);
 assert.ok(css.includes('.v33-world-option'));
 assert.ok(css.includes('.a-header.v33-header'));
 assert.ok(!css.includes('/screens/'));
 assert.ok(exists('LANCER_KI_ARENA_V33_WINDOWS.bat'));
});
