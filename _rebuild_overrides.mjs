import fs from 'fs';
import path from 'path';
import { pathToFileURL } from 'url';

globalThis.document = { baseURI: pathToFileURL(process.cwd() + '/').href };

const gearDir = path.join('assets', 'v51', 'gear');
const files = fs.existsSync(gearDir)
  ? fs.readdirSync(gearDir).filter((f) => f.endsWith('.webp') && fs.statSync(path.join(gearDir, f)).size > 5000)
  : [];

const { all } = await import('./src/v40/engine.js');
const A = all();
const gear = [...A.items, ...A.relics];

function safe(eid) {
  return eid.replace(/[^a-zA-Z0-9._-]+/g, '_') + '.webp';
}

const byFile = new Map(files.map((f) => [f, `assets/v51/gear/${f}`]));
const mapping = {};
const missing = [];

for (const g of gear) {
  const f = safe(g.id);
  if (byFile.has(f)) {
    mapping[g.id] = byFile.get(f);
  } else {
    missing.push({
      id: g.id,
      name: g.name,
      category: g.category || 'relique',
      universe: g.universe,
    });
  }
}

const lines = [
  '/* Auto-scraped gear art — queries always use object name + universe. */',
  'export const GEAR_ART_OVERRIDES = {',
  ...Object.keys(mapping)
    .sort()
    .map((id) => `  ${JSON.stringify(id)}: ${JSON.stringify(mapping[id])},`),
  '};',
  '',
];
fs.writeFileSync('src/v51/gear-art-overrides.js', lines.join('\n'));
fs.mkdirSync('data/REPORTS_V44', { recursive: true });
fs.writeFileSync('data/REPORTS_V44/_need_scrap_gear.json', JSON.stringify(missing, null, 2));
console.log(JSON.stringify({ files: files.length, overrides: Object.keys(mapping).length, missing: missing.length }, null, 2));
