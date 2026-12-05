import {catalog} from '../src/v40/engine.js';
import {OBJECT_ART} from '../src/v43/object-art.js';
import {APPROVED_ART} from '../src/v44/approved-art.js';
import {RECOVERED_ART} from '../src/v47/recovered-art.js';
import {gearArt40, artStatus43} from '../src/v40/art.js';
import fs from 'fs';

const c = catalog(['DB','ONEPIECE','NARUTO','HXH','JOJO','BERSERK']);
const items = c.items || [];
let hit = 0, miss = 0;
const missList = [];
const status = {};
for (const g of items) {
  const rec = APPROVED_ART[g.id] || RECOVERED_ART[g.id] || OBJECT_ART[g.id] || null;
  const st = artStatus43(g);
  status[st] = (status[st] || 0) + 1;
  const path = gearArt40(g);
  if (!rec || path.includes('missing-object')) {
    miss++;
    if (missList.length < 40) missList.push({ id: g.id, cat: g.category, name: g.name, st, path });
  } else hit++;
}
console.log(JSON.stringify({ total: items.length, hit, miss, status, sampleMiss: missList }, null, 2));

// fuzzy: how many object-art keys look like gear
const oaKeys = Object.keys(OBJECT_ART);
const gearLike = oaKeys.filter(k => /arme|armure|outil|consom|weapon|armor|item/i.test(k));
console.log('OBJECT_ART total', oaKeys.length, 'gearLike keys', gearLike.length);
console.log('sample oa gear', gearLike.slice(0, 15));
console.log('sample item ids', items.slice(0, 10).map(g => g.id));

// check if stripping -item suffix helps
let rescued = 0;
for (const g of missList) {
  const alt = g.id.replace(/-item$/, '');
  if (OBJECT_ART[alt] || APPROVED_ART[alt]) rescued++;
}
console.log('rescued by stripping -item among sample', rescued);
