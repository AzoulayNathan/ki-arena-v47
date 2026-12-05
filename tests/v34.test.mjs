import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import {MODES,artForMode} from '../src/v17/mode-carousel.js';
import {WORLD_HEROES,WORLD_LANDSCAPES} from '../src/v33/world-heroes.js';
import {packArt} from '../src/v15/theme.js';
import {actTheme} from '../src/v14/acts.js';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const source=x=>readFileSync(path.join(root,x),'utf8');
const exists=x=>existsSync(path.join(root,x));
const W=['DB','HXH','NARUTO','ONEPIECE','JOJO','BERSERK'];
test('V34: active pages module contains the real 6-world UI and keeps original options',()=>{
 const pages=source('src/v19/pages.js'),ui=source('src/v19/ui.js');
 assert.match(ui,/import \{setupMarkup,mixedDraftMarkup,decoratePages\} from '\.\/pages\.js'/);
 for(const token of ['v34-world-selection','v34-world-grid','a-use-collection','a-seed','a-import-run'])assert.ok(pages.includes(token),token);
 assert.ok(ui.includes('function worldChecks()'));
 for(const token of ['name="world"','v33-world-character','data-card-id'])assert.ok(ui.includes(token),token);
});
test('V34: no duplicate screenshot UI layer and corrected stylesheet loads last',()=>{
 const html=source('index.html');
 assert.ok(!html.includes('src/v32/operation-v32.css'));
 assert.ok(html.includes('src/v34/fidelity.css'));
 assert.ok(html.indexOf('src/v34/fidelity.css')>html.indexOf('src/v33/overhaul.css'));
 const css=source('src/v34/fidelity.css');
 for(const token of ['.v34-world-selection','.v34-world-launch','.v33-nav-link','.v31-mode','.a-map-scene','.v192-booster'])assert.ok(css.includes(token),token);
});
test('V34: six world selectors, packs, and 16 mode images are valid paths',()=>{
 for(const w of W){assert.ok(exists(WORLD_HEROES[w].portrait));assert.ok(exists(WORLD_LANDSCAPES[w]));const imgs=packArt(w);assert.ok(exists(imgs.closed));assert.ok(exists(imgs.open));}
 assert.equal(MODES.length,16);
 for(const [key,,, ,,,role] of MODES){const art=artForMode(key,role,'JOJO');assert.ok(exists(art),`missing ${key}: ${art}`);assert.ok(!art.includes('_visuel_avec_libelle'),`baked label ${key}`);}
});
test('V34: 6 solo act backgrounds and 3 arcade specific art references',()=>{
 for(let i=0;i<6;i++)assert.ok(exists(actTheme(i).background));
 const arcade=source('src/v15/arcade.js');
 for(const slug of ['MEMOIRE','INTRUS','RELAIS'])assert.ok(arcade.includes(slug+'_art.webp'));
 const ui=source('src/v19/ui.js');assert.ok(ui.includes('assets/v33/solo/nodes/camp.webp'));
});
test('V34: no static picture used as a screenshot background in active home or setup',()=>{
 const home=source('src/v15/home.js');const pages=source('src/v19/pages.js');
 assert.ok(home.includes('v31-world-btn'));
 assert.ok(pages.includes('v34-world-selection'));
 assert.ok(!source('index.html').includes('assets/v33/screens/'));
});
