import fs from 'fs';
import assert from 'assert/strict';
import {finishFromRoll,normalizeFinish,FINISHES,finishMultiplier,gearMultiplier} from '../src/v51/editions.js';
import {cinemaCard,RANKS} from '../src/v47/cards.js';
import {ensureStarterPack,grantCreatorPacks,openPack,collectionState,pendingPacks} from '../src/v19/collection-rewards.js';
import * as E from '../src/v40/engine.js';

const app = fs.readFileSync('src/v40/app.js', 'utf8');
const eng = fs.readFileSync('src/v40/engine.js', 'utf8');
const idx = fs.readFileSync('index.html', 'utf8');

const checks = {
  shopReroll: app.includes("a==='shop-reroll'") && eng.includes('rerollShop'),
  treasure: eng.includes('treasureOffers') && app.includes('treasure-pick'),
  equipTwo: eng.includes('gearCat'),
  v50: app.includes('animate50') && app.includes('sfx50'),
  shop51: app.includes('shop51') && app.includes('launchPack'),
  editions: app.includes('FINISHES') && app.includes('EDITION_LABEL'),
  mystery51: app.includes('mystery51-back'),
  framesV51: fs.readFileSync('src/v47/cards.js', 'utf8').includes('assets/v51/frames'),
  finishMul: eng.includes('finishMultiplier') && eng.includes('gearMultiplier'),
  polishCss: idx.includes('v51/polish.css'),
  objectArt: eng.includes('gearPortrait') || eng.includes('OBJECT_ART'),
};
console.log('wiring', checks);
const bad = Object.entries(checks).filter(([, v]) => !v).map(([k]) => k);
assert.equal(bad.length, 0, 'missing: ' + bad.join(','));

// edition odds
const counts = {};
for (let i = 0; i < 1000; i++) {
  const f = finishFromRoll(i);
  counts[f] = (counts[f] || 0) + 1;
}
assert.deepEqual(counts, { infinite: 1, ultimate: 10, gold: 100, black: 445, white: 444 });
assert.deepEqual(FINISHES.map((f) => Math.round((finishMultiplier(f) - 1) * 100)), [0, 0, 10, 20, 30]);
assert.equal(gearMultiplier('ultimate'), 1.2);
assert.equal(gearMultiplier('infinite'), 1.3);

// frames
for (const r of RANKS) for (const f of FINISHES) {
  assert.ok(fs.existsSync(`assets/v51/frames/${r}-${f}.svg`), `${r}-${f}`);
}
for (const w of ['db', 'hxh', 'naruto', 'onepiece', 'jojo', 'berserk']) {
  assert.ok(fs.existsSync(`assets/v51/packs/${w}.webp`), w);
}
for (const k of ['atk', 'hp', 'vit']) assert.ok(fs.existsSync(`assets/v51/icons/${k}.svg`), k);

// cinema face
const h = E.all().heroes[0];
const face = cinemaCard(h, { finish: 'infinite', art: h.portrait || '', effects: h.effects || [] });
assert.ok(face.includes('material-infinite'));
assert.ok(face.includes('assets/v51/frames/'));
assert.ok(face.includes('data-stat="vit"'));

// unit multipliers
for (const f of FINISHES) {
  const u = E.unit(h, f);
  assert.equal(u.attack, Math.round(h.attack * finishMultiplier(f)));
}

// packs collection
const storage = (() => {
  const m = new Map();
  return { getItem: (k) => m.get(k) ?? null, setItem: (k, v) => m.set(k, v) };
})();
const pack = ensureStarterPack('DB', storage);
assert.equal(pack.cards.length, 5);
assert.ok(pack.cards.every((c) => FINISHES.includes(normalizeFinish(c.finish))));
openPack(pack.id, storage);
assert.equal(pendingPacks(storage).length, 0);
const minted = grantCreatorPacks(2, ['DB', 'HXH'], storage);
assert.equal(minted.length, 2);

// shop reroll still works
const r = E.createRun(['DB']);
while (r.phase === 'draft') E.chooseDraft(r, r.offers[0].token);
r.phase = 'map';
r.step = 1;
r.lane = 1;
const shop = { id: 's', row: 1, lane: 1, kind: 'shop', done: false };
r.map[1] = [shop];
E.enterNode(r, shop.id);
r.coins = 200;
assert.equal(E.shopRerollPrice(r), 25);
assert.equal(E.rerollShop(r), true);
assert.equal(E.shopRerollPrice(r), 50);

// portrait paths exist for sample heroes/gear
const cat = E.catalog(['DB']);
let miss = 0;
for (const x of [...cat.heroes.slice(0, 40), ...cat.items.slice(0, 40), ...cat.relics.slice(0, 10)]) {
  const path = x.portrait;
  if (path && !fs.existsSync(path)) miss++;
}
console.log({ samplePortraitMiss: miss, heroes: cat.heroes.length, items: cat.items.length });
assert.ok(miss < 5, 'too many missing portraits in sample');

console.log('V51 OK');
