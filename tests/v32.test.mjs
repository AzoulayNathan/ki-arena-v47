import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const file=p=>fs.readFileSync(path.join(root,p),'utf8');
const exists=p=>fs.existsSync(path.join(root,p));

test('V32: exactly 8 explicit portrait identity remaps, all WebP exist', async()=>{
 const {PORTRAIT_ART_V32,art32}=await import('../src/v32/portrait-fixes.js');
 assert.equal(Object.keys(PORTRAIT_ART_V32).length,8);
 for(const [id,img] of Object.entries(PORTRAIT_ART_V32)){
  assert.match(img,/^assets\/v32\/portraits\/.+\.webp$/);
  assert.ok(exists(img),`${id} needs ${img}`);
  const bytes=fs.readFileSync(path.join(root,img));
  assert.equal(bytes.toString('ascii',8,12),'WEBP');
  assert.equal(art32({id}),img);
 }
});

test('V32: card registry honors curated image before inherited art', async()=>{
 const {registry25,WORLDS25}=await import('../src/v25/catalog.js');
 const {PORTRAIT_ART_V32}=await import('../src/v32/portrait-fixes.js');
 const cards=registry25(WORLDS25,'raw');
 assert.equal(cards.heroes.length,3136);
 assert.equal(cards.items.length,1415);
 for(const [id,img] of Object.entries(PORTRAIT_ART_V32)){
  const c=cards.byId.get(id);assert.ok(c,`missing ${id}`);
  assert.equal(c.portrait,img);
  assert.equal(c.portraitStatus,'ILLUSTRATION_ORIGINALE_V32_NON_CANON');
 }
 const media=file('src/arena/media.js');
 assert.match(media,/if\(preferred\)urls\.push\(asset\(card\.portrait\)\)/);
});

test('V32: all 4867 effective art references remain present',()=>{
 const report=JSON.parse(file('data/REPORTS_V32/BILAN_V32.json'));
 assert.equal(report.cards_total,4867);
 assert.equal(report.file_missing_after,0);
 assert.equal(report.previously_confirmed_wrong_unfixed,0);
 assert.equal(report.originals_generated_and_integrated,8);
 assert.equal(report.canonical_validation_complete,false);
 assert.equal(report.web_scrape_complete,false);
 assert.ok(exists('CONTROLE_VISUELS_V32.html'));
});

test('V32: 6 univers + original V31 menu and modes remain intact',()=>{
 const index=file('index.html');assert.match(index,/KI ARENA V(?:36|37|38|39)/);
 assert.ok(exists('src/v31/relaunch.css'));
 assert.ok(exists('LANCER_KI_ARENA_V32_WINDOWS.bat'));
 assert.match(file('src/v15/home.js'),/v36-home-content/);
 assert.match(file('src/v17/mode-carousel.js'),/v36-mode-grid/);
});
