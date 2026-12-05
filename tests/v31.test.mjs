import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';import path from 'node:path';import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const file=p=>fs.readFileSync(path.join(root,p),'utf8');
const exists=p=>fs.existsSync(path.join(root,p));

test('V31: accueil réécrit, CTA jouable et 6 boutons de choix du monde',async()=>{
 globalThis.document={baseURI:'http://localhost:4173/',addEventListener(){}};
 globalThis.localStorage={getItem(){return null;},setItem(){}};
 const {homeMarkup}=await import('../src/v15/home.js');const html=homeMarkup({});
 assert.match(html,/v36-home-content/);assert.match(html,/data-a="adventure"/);
 assert.match(html,/class="v31-world-btn v36-world-tile /);
 assert.equal((html.match(/class="v31-world-btn v36-world-tile /g)||[]).length,6);
 assert.ok(!html.includes('class="v15-wheel"'),'old wheel layout must be gone');
 assert.match(html,/id="v36-modes"/);
});

test('V31: 16 jeux dans grille filtrable avec les actions originales',async()=>{
 globalThis.document={baseURI:'http://localhost:4173/',addEventListener(){}};
 const {MODES,modesMarkup}=await import('../src/v17/mode-carousel.js');
 assert.equal(MODES.length,16);
 const h=modesMarkup('DB',{});
 assert.equal((h.match(/class="v31-mode v36-mode"/g)||[]).length,16);
 for(const mode of ['solo','amis','arcade','collection'])assert.match(h,new RegExp(`data-v31-filter="${mode}"`));
 for(const action of ['setup','collection','party','mini','arcade'])assert.ok(h.includes(`data-a="${action}"`));
 assert.match(h,/v36-mode-grid/);
});

test('V31: 6 boosters fermés distincts et états ouverts différents',()=>{
 const worlds=['db','hxh','naruto','onepiece','jojo','berserk'];const signatures=[];
 for(const w of worlds){const paths=['closed','open'].map(s=>`assets/worlds/${w}/pack-${s}.webp`);for(const p of paths)assert.ok(exists(p),p);
  const [a,b]=paths.map(p=>crypto.createHash('sha256').update(fs.readFileSync(path.join(root,p))).digest('hex'));
  assert.notEqual(a,b,`states identical ${w}`);signatures.push(a);
 }
 assert.equal(new Set(signatures).size,6);
 const source=file('src/v192/packs.js');assert.ok(source.includes("packArt(world)"));assert.ok(!source.includes('assets/v192/boosters.webp'));
});

test('V31: 4867 références décodables, catalogue conservé, audit honnête',async()=>{
 const report=JSON.parse(file('data/REPORTS_V31/BILAN_VERIFICATION_V31.json'));
 assert.equal(report.cards_total,4867);assert.equal(report.file_missing,0);assert.equal(report.file_invalid,0);
 assert.equal(report.canonical_verification_not_complete,true);
 const {registry25,WORLDS25}=await import('../src/v25/catalog.js');const c=registry25(WORLDS25,'raw');
 assert.equal(c.heroes.length,3136);assert.equal(c.items.length,1415);
 assert.equal(c.byId.get('NARUTO:naruto-naruto-uzumaki-shippuden-base').portrait,'assets/v31/corrected/naruto-naruto-uzumaki-shippuden-base.webp');
});

test('V31: feuille CSS nouvelle structure, pas de changement du moteur',()=>{
 const index=file('index.html');assert.ok(index.includes('src/v31/relaunch.css'));
 const css=file('src/v31/relaunch.css');for(const k of ['.v31-home','.v31-mode-grid','.v31-world-grid','.v192-booster'])assert.ok(css.includes(k));
 assert.ok(exists('LANCER_KI_ARENA_V31_WINDOWS.bat'));
});
