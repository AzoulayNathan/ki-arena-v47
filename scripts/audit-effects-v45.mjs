import fs from 'node:fs';
import path from 'node:path';
import * as E from '../src/v40/engine.js';

const outDir=path.resolve('reports');
fs.mkdirSync(outDir,{recursive:true});
const rows=[];
for(const world of E.WORLDS){
  const c=E.catalog([world]);
  for(const g of c.items){
    rows.push({
      id:g.id, universe:g.universe, name:g.name, category:g.category, rarity:g.rarity7,
      atk:g.baseBoosts?.atk||0, hp:g.baseBoosts?.hp||0, speed:g.baseBoosts?.speed||0,
      effectCount:(g.effects||[]).length, effects:(g.effects||[]).map(e=>e.op||e.type||'').join('|'),
      summary:(g.boostSummary||[]).join(' · ')
    });
  }
}
const header=Object.keys(rows[0]);
const csv=[header.join(';'),...rows.map(r=>header.map(k=>String(r[k]??'').replace(/;/g,',')).join(';'))].join('\n');
fs.writeFileSync(path.join(outDir,'gear_effects_audit_v45.csv'),csv,'utf8');
const summary={
  items:rows.length,
  withAtk:rows.filter(r=>r.atk>0).length,
  withHp:rows.filter(r=>r.hp>0).length,
  withSpeed:rows.filter(r=>r.speed>0).length,
  zeroBoosts:rows.filter(r=>!r.atk && !r.hp && !r.speed).length,
  zeroEffects:rows.filter(r=>!r.effectCount).length
};
fs.writeFileSync(path.join(outDir,'gear_effects_summary_v45.json'),JSON.stringify(summary,null,2));
console.log(summary);
