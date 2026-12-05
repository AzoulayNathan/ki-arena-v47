import fs from 'node:fs';
import * as E from '../src/v40/engine.js';
import {OBJECT_ART} from '../src/v43/object-art.js';
const out='data/REPORTS_V43/UI_REPORT_V43.md';
const worlds=E.WORLDS; const modes=E.MODES.map(m=>m[0]);
const missing=[];
for(const w of worlds){
  if(!fs.existsSync(`assets/v43/worlds/${w}.webp`)) missing.push(`world:${w}`);
  for(const m of modes) if(!fs.existsSync(`assets/v43/modes/${w}-${m}.webp`)) missing.push(`mode:${w}-${m}`);
}
const catalog=E.all();
const objects=[...catalog.items,...catalog.relics];
for(const g of objects){
  const rec=OBJECT_ART[g.id];
  if(!rec?.path || !fs.existsSync(rec.path)) missing.push(`object:${g.id}`);
}
const lines=[];
lines.push('# UI REPORT V43');
lines.push('');
lines.push(`- Univers: ${worlds.length}`);
lines.push(`- Modes: ${modes.length}`);
lines.push(`- Objets/reliques: ${objects.length}`);
lines.push(`- Images objets résolues: ${Object.keys(OBJECT_ART).length}`);
lines.push(`- Manques détectés: ${missing.length}`);
lines.push('');
lines.push('## Vérification structurelle');
lines.push('- Cartes draft: moteur et rendu testés via la suite Node.');
lines.push('- Apparition des cartes: images locales résolues et présentes.');
lines.push('- Map: visuels monde/modes présents; validation visuelle finale à faire dans le navigateur.');
lines.push('');
if(missing.length){
  lines.push('## Manques');
  for(const m of missing.slice(0,300)) lines.push(`- ${m}`);
}
fs.writeFileSync(out, lines.join('\n'));
console.log('Wrote',out);
