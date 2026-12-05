import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {registry25,RARITIES7} from '../src/v25/catalog.js';
import {cardMarkup21} from '../src/v21/cards.js';
import {draftMarkup36} from '../src/v36/draft.js';
import {rawPortraitUrl,cardArtFallbackChain} from '../src/v19/media.js';
import {V37_PORTRAIT_OVERRIDES} from '../src/v37/portrait-overrides.js';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
globalThis.document??={baseURI:'http://kiarena.invalid/'};
const reg=registry25(['DB','HXH','NARUTO','ONEPIECE','JOJO','BERSERK']);
const cards=['DB:db-goku-adulte-kaioken','DB:db-goku-super-saiyan-blue','ONEPIECE:onepiece-monkey-d-luffy-gear-5-nika'].map(id=>reg.byId.get(id));
test('V37: seven rarity visual layers, labels, effects count and no muted form',()=>{
 assert.equal(RARITIES7.length,7);
 for(const h of cards){const html=cardMarkup21(h,{seed:'ARENA',edition:'black'});
  assert.match(html,/data-rarity7="(?:common|uncommon|rare|super_rare|epic|legendary|divine)"/);
  assert.match(html,/<span class="v21-card-form">/);
  assert.match(html,/<span class="v21-card-stats">/);
  assert.match(html,/<span class="v37-effect-count"/);
  assert.match(html,/data-fallbacks=/);
 }
 const style=fs.readFileSync(path.join(root,'src/v37/repair.css'),'utf8');
 assert.match(style,/\.rarity-legendary \.v21-card-form/);
 assert.match(style,/rarity7-epic/);
 assert.match(style,/rarity7-divine/);
});
test('V37: draft keeps three actual selectable offers and live stats',()=>{
 const offers=cards.map((h,i)=>({id:h.id,token:'selection-'+i,band:'rare',revealed:true}));
 const html=draftMarkup36({run:{step:0,offers,units:[],items:[]},c:reg,hud:'',fighter:h=>cardMarkup21(h,{seed:'ARENA'}),gearCard:h=>cardMarkup21(h,{equipment:true}),btn:()=>''});
 assert.equal((html.match(/class="v36-draft-choice rarity7-/g)||[]).length,3);
 assert.equal((html.match(/data-a="draft"/g)||[]).length,3);
 assert.match(html,/class="v36-draft-stats"/);
 assert.match(html,/class="v36-draft-details"/);
});
test('V37: known portrait errors point to existing recognizable files, Gear 5 is actual Gear 5 art',()=>{
 for(const [id,p] of Object.entries(V37_PORTRAIT_OVERRIDES)){
  assert.ok(reg.byId.has(id),id);
  assert.ok(fs.existsSync(path.join(root,p)),p);
  const h=reg.byId.get(id);
  assert.equal(rawPortraitUrl(h).split('/').slice(-2).join('/'),p.split('/').slice(-2).join('/'));
  assert.ok(cardArtFallbackChain(h,{seed:'ARENA',raw:true,preferSpecial:false})[0].endsWith(p));
 }
 assert.equal(V37_PORTRAIT_OVERRIDES['ONEPIECE:onepiece-monkey-d-luffy-gear-5-nika'],'assets/v27/portraits/luffy-gear5.webp');
});
test('V37: stable styling is last and real renderer applies it',()=>{
 const index=fs.readFileSync(path.join(root,'index.html'),'utf8');
 const ui=fs.readFileSync(path.join(root,'src/v19/ui.js'),'utf8');
 assert.match(index,/<link rel="stylesheet" href="\.\/src\/v39\/refonte\.css"\/><\/head>/);
 assert.match(ui,/document\.body\.classList\.add\('v37-stable'\)/);
 assert.match(index,/<title>KI ARENA V(?:37|38|39)/);
});
