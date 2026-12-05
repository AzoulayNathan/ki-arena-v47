import fs from 'node:fs';
import path from 'node:path';
import * as E from '../src/v40/engine.js';
import {PORTRAITS40} from '../src/v40/portraits.js';
import {OBJECT_ART} from '../src/v43/object-art.js';
import {RELICS25} from '../src/v25/relics.js';
const outDir=path.resolve('reports');
fs.mkdirSync(outDir,{recursive:true});
const rows=[];
for(const world of E.WORLDS){
  const c=E.catalog([world]);
  for(const h of c.heroes){
    const rec=PORTRAITS40[h.id]||{path:h.portrait,status:h.artStatus||'UNKNOWN'};
    const reason=/ORIGINAL|DOWNLOADED_CHARACTER_REFERENCE/.test(rec.status)?'ok':'review_identity_or_form';
    rows.push({kind:'hero',id:h.id,universe:h.universe,name:h.name,rarity:h.rarity7,path:rec.path||'',status:rec.status||'',review:reason});
  }
  for(const g of c.items){
    const p=OBJECT_ART[g.id]||'';
    const reason=!p?'missing':/missing|atlas/i.test(p)?'review_placeholder':g.isDevilFruit?'review_canonical_fruit':'ok';
    rows.push({kind:'item',id:g.id,universe:g.universe,name:g.name,rarity:g.rarity7,path:p,status:'OBJECT_ART',review:reason});
  }
}
for(const r of RELICS25){
  const p=OBJECT_ART[r.id]||'';
  const reason=!p?'missing':/missing|atlas/i.test(p)?'review_placeholder':'ok';
  rows.push({kind:'relic',id:r.id,universe:r.universe,name:r.name,rarity:r.rarity7,path:p,status:'OBJECT_ART',review:reason});
}
const header=Object.keys(rows[0]);
const csv=[header.join(';'),...rows.map(r=>header.map(k=>String(r[k]??'').replace(/;/g,',')).join(';'))].join('\n');
fs.writeFileSync(path.join(outDir,'image_review_queue_v45.csv'),csv,'utf8');
const summary=rows.reduce((acc,r)=>{acc.total++;acc[r.review]=(acc[r.review]||0)+1;return acc},{total:0});
fs.writeFileSync(path.join(outDir,'image_review_summary_v45.json'),JSON.stringify(summary,null,2));
console.log(summary);
