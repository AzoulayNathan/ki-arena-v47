import {all} from '../src/v40/engine.js';
import fs from 'node:fs';
const c=all();fs.mkdirSync('data/REPORTS_V43',{recursive:true});fs.writeFileSync('data/REPORTS_V43/catalog-input.json',JSON.stringify({items:c.items,relics:c.relics,heroes:c.heroes.map(({id,name,portrait,universe})=>({id,name,portrait,universe}))},null,2));
