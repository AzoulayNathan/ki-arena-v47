import fs from 'fs';
import {registry25,WORLDS25} from '../src/v25/catalog.js';
import {RELICS25} from '../src/v25/relics.js';
import {EQUIPMENT_ART_V30} from '../src/v30/equipment-art.js';
import {relicCardEffects36} from '../src/v36/relic-effects.js';
const c=registry25(WORLDS25,'raw');
const cards=[
 ...c.heroes.map(x=>({id:x.id,universe:x.universe,type:'personnage',name:x.name,form:x.form,rarity7:x.rarity7,legacyRarity:x.rarity,effects:x.effects.length,image:x.portrait,artStatus:x.portraitStatus||'UNKNOWN'})),
 ...c.items.map(x=>({id:x.id,universe:x.universe,type:x.category,name:x.name,form:'',rarity7:x.rarity7,legacyRarity:x.rarity,effects:x.effects.length,image:EQUIPMENT_ART_V30[x.id],artStatus:'ASSET_PRESENT_CANON_UNVERIFIED'})),
 ...RELICS25.map(x=>({id:x.id,universe:x.universe,type:'relique',name:x.name,form:'',rarity7:x.rarity7,legacyRarity:x.rarity,effects:relicCardEffects36(x).length,image:x.asset,artStatus:'ASSET_PRESENT_CANON_UNVERIFIED'}))
];
fs.mkdirSync('data/REPORTS_V36',{recursive:true});
fs.writeFileSync('data/REPORTS_V36/CARTES_V36.json',JSON.stringify(cards));
console.log('exported',cards.length,'cards');
