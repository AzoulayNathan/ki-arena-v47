import { writeFileSync, mkdirSync } from 'node:fs';
import { OBJECT_ART } from '../src/v43/object-art.js';
import * as E from '../src/v40/engine.js';
mkdirSync('reports', { recursive: true });
const rows = [];
for (const w of E.WORLDS) {
  const c = E.catalog([w]);
  for (const g of [...c.items, ...c.relics]) {
    const raw = OBJECT_ART[g.id] || g.portrait || '';
    const path = typeof raw === 'object' ? raw.path || '' : raw;
    rows.push({ id: g.id, universe: g.universe, name: g.name, category: g.category || 'relique', path });
  }
}
writeFileSync('reports/object_art_paths_v45.json', JSON.stringify(rows));
const buckets = {};
for (const r of rows) {
  let b = 'other';
  if (!r.path) b = 'empty';
  else if (/v44\/original|v45\/original/i.test(r.path)) b = 'original_default';
  else if (/atlas/i.test(r.path)) b = 'atlas';
  else if (/equipment\//i.test(r.path)) b = 'equipment_scraped';
  else if (/approved|v45\/approved/i.test(r.path)) b = 'approved';
  else if (/\.svg$/i.test(r.path)) b = 'svg_icon';
  buckets[b] = (buckets[b] || 0) + 1;
}
console.log(JSON.stringify({ total: rows.length, buckets }, null, 2));
