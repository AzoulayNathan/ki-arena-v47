import fs from 'fs';
import * as E from '../src/v40/engine.js';
const app = fs.readFileSync('src/v40/app.js', 'utf8');
const eng = fs.readFileSync('src/v40/engine.js', 'utf8');
console.log({
  handler: app.includes("if(a==='shop-reroll')"),
  ui: app.includes('shop-reroll-box'),
  objectImport: eng.includes("object-art.js"),
  rerollFn: typeof E.rerollShop === 'function',
  priceFn: typeof E.shopRerollPrice === 'function',
});
const r = E.createRun(['DB']);
while (r.phase === 'draft') E.chooseDraft(r, r.offers[0].token);
r.phase = 'map';
r.step = 1;
r.lane = 1;
const shop = { id: 'test-shop', row: 1, lane: 1, kind: 'shop', done: false };
r.map[1] = [shop];
E.enterNode(r, shop.id);
r.coins = 200;
const a = E.shopRerollPrice(r);
E.rerollShop(r);
const b = E.shopRerollPrice(r);
console.log({ prices: [a, b], ok: a === 25 && b === 50 });
const cat = E.catalog(['ONEPIECE']);
const fruits = cat.items.filter((g) => /fruit/i.test(g.id) && g.portrait).length;
console.log({ fruitPortraits: fruits, sampleRelic: cat.relics[0]?.portrait?.slice(0, 40) });
