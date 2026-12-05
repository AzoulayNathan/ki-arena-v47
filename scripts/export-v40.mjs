import {gearArt40,artStatus43} from '../src/v40/art.js';
import fs from 'node:fs';import {all} from '../src/v40/engine.js';import {relicCardEffects36} from '../src/v36/relic-effects.js';
const c=all();const rows=[['id','univers','nom','forme','type','rarete','PV','ATQ','VIT','nombre_effets','effets','image','validation_image','bonus_atq_pct','bonus_pv_pct','soin','tier']];
for(const h of [...c.heroes,...c.items,...c.relics]){const effects=h.params?relicCardEffects36(h):h.effects;rows.push([h.id,h.universe,h.name,h.form||'',h.category|| (h.params?'relique':'personnage'),h.rarity7||h.rarity,h.maxHp||'',h.attack||'',h.speed||'',effects.length,effects.map(e=>e.name+' : '+e.description).join(' | '),h.category||h.params?gearArt40(h):h.portrait,h.category||h.params?artStatus43(h):h.artStatus||'ILLUSTRATION_TYPE',h.atk||'',h.effect==='hp'?h.shield||'':'',h.heal||'',h.tier||'']);}
const quote=s=>'"'+String(s??'').replaceAll('"','""')+'"';fs.writeFileSync('data/REPORTS_V40/CATALOGUE_V40_COMPLET.csv','\ufeff'+rows.map(r=>r.map(quote).join(';')).join('\n'));console.log(rows.length-1,'cartes exportées');

fs.writeFileSync('data/REPORTS_V40/CATALOGUE_V40_COMPLET.json',JSON.stringify({version:40,heroes:c.heroes.map(h=>({...h,image:h.portrait})),equipment:c.items.map(h=>({...h,image:gearArt40(h)})),relics:c.relics.map(h=>({...h,image:gearArt40(h)}))},null,2));
