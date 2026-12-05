import { writeFileSync, mkdirSync } from 'node:fs';
import { PORTRAITS40 } from '../src/v40/portraits.js';
import { OBJECT_ART } from '../src/v43/object-art.js';
import * as E from '../src/v40/engine.js';
mkdirSync('reports', { recursive: true });
const rows = [];
for (const w of E.WORLDS) {
  const c = E.catalog([w]);
  for (const h of c.heroes) {
    const rec = PORTRAITS40[h.id] || { path: h.portrait, status: h.artStatus || '' };
    rows.push({ kind: 'hero', id: h.id, universe: h.universe, name: h.name, path: rec.path || h.portrait || '', status: rec.status || '' });
  }
  for (const g of c.items) {
    rows.push({ kind: 'item', id: g.id, universe: g.universe, name: g.name, path: OBJECT_ART[g.id] || '', status: 'OBJECT_ART' });
  }
}
writeFileSync('reports/art_paths_v45.json', JSON.stringify(rows));
console.log('rows', rows.length);
