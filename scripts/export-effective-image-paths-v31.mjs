import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
import {registry25,WORLDS25} from '../src/v25/catalog.js';
import {EQUIPMENT_ART_V30} from '../src/v30/equipment-art.js';
import {EQUIPMENT_ART_V31} from '../src/v31/equipment-fixes.js';
import {RELICS25} from '../src/v25/relics.js';
const dir=path.dirname(fileURLToPath(import.meta.url)),root=path.resolve(dir,'..');
const c=registry25(WORLDS25,'raw');
const out=[];
for(const h of c.heroes)out.push({id:h.id,world:h.universe,category:'personnage',name:h.name,form:h.form||'',rarity:h.rarity,path:h.portrait||'',status:h.portraitStatus||'UNVERIFIED'});
for(const g of c.items){const id=g.sourceId||g.id.split(':').at(-1);const folder={DB:'db',HXH:'hxh',NARUTO:'naruto',ONEPIECE:'onepiece',JOJO:'jojo',BERSERK:'berserk'}[g.universe];const candidates=[EQUIPMENT_ART_V31[g.id],EQUIPMENT_ART_V30[g.id],g.image,`assets/equipment/${folder}/${id}.webp`].filter(Boolean);const img=candidates.find(p=>fs.existsSync(path.join(root,p)))||'';out.push({id:g.id,world:g.universe,category:g.category,name:g.name,form:'',rarity:g.rarity,path:img,status:EQUIPMENT_ART_V31[g.id]?'ORIGINAL_STYLIZED_V31':img?'FILE_EXISTS_UNVERIFIED':'MISSING'});}
for(const g of RELICS25)out.push({id:g.id,world:g.universe,category:'relique',name:g.name,form:'',rarity:g.rarity,path:g.asset||'',status:g.asset?'FILE_EXISTS_UNVERIFIED':'MISSING'});
const filepath=path.join(root,'data/REPORTS_V31/EFFECTIVE_PATHS.json');fs.mkdirSync(path.dirname(filepath),{recursive:true});fs.writeFileSync(filepath,JSON.stringify(out));console.log('Exported',out.length,'paths',filepath);
