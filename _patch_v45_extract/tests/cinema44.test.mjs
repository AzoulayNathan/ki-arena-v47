import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {all} from '../src/v40/engine.js';
import {gearArt40} from '../src/v40/art.js';
import {renderCinema,rarities,finishes} from '../src/v44/cinema.js';
test('Cinema: seven architectures and three visible materials, every catalog entry can render',()=>{
 const c=all(), cards=[...c.heroes,...c.items,...c.relics];assert.equal(cards.length,4788);
 for(const h of cards){
  const gear=!!(h.category||h.params),image=gear?gearArt40(h):h.portrait;assert.ok(fs.existsSync(image),h.id);
  const x=renderCinema({name:h.name,image,stats:gear?[{label:'Effets',value:h.effects?.length||1}]:[{label:'PV',value:h.maxHp},{label:'ATQ',value:h.attack},{label:'VIT',value:h.speed}],effects:(h.effects||[]).map(e=>e.name||e.op)}, {rarity:h.rarity7||h.rarity,finish:'black'});
  assert.ok(x.includes('<svg')&&x.includes('href="assets/'),h.id);assert.ok(!x.includes('KI/4'));
 }
 const h={name:'Test',image:c.heroes[0].portrait,stats:[{label:'PV',value:840},{label:'ATQ',value:320},{label:'VIT',value:86}]};
 for(const r of rarities)for(const f of finishes){const x=renderCinema(h,{rarity:r.id,finish:f.id});assert.ok(x.includes(`data-rarity="${r.id}"`)&&x.includes(`data-finish="${f.id}"`));}
});
