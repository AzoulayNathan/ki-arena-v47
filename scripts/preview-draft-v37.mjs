import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {registry25} from '../src/v25/catalog.js';
import {cardMarkup21} from '../src/v21/cards.js';
import {draftMarkup36} from '../src/v36/draft.js';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
globalThis.document={baseURI:'http://kiarena.invalid/'};
const r=registry25(['DB','NARUTO','ONEPIECE']);
const targets=['DB:db-goku-adulte-kaioken','DB:db-goku-super-saiyan-blue','ONEPIECE:onepiece-monkey-d-luffy-gear-5-nika'];
const cards=targets.map(id=>r.byId.get(id));if(cards.some(x=>!x))throw Error('Missing fixture');
const run={step:1,units:[{cardId:'NARUTO:naruto-sasuke-uchiha-rinnegan'}],items:[],offers:targets.map((id,i)=>({id,token:id+'-'+i,band:'rare',revealed:true}))};
const fighter=h=>'<article class="a-card studio is-clickable is-small">'+cardMarkup21(h,{seed:'ARENA',edition:'black'})+'</article>';
const draft=draftMarkup36({run,c:r,hud:'',fighter,gearCard:()=>'',btn:()=>''});
const embeds={};
function embed(url){if(embeds[url])return embeds[url];const rel=decodeURIComponent(url.replace(/^http:\/\/kiarena\.invalid\//,''));const file=path.join(root,rel);return embeds[url]=fs.existsSync(file)?'data:image/webp;base64,'+fs.readFileSync(file).toString('base64'):url;}
let html=draft.replace(/src="http:\/\/kiarena\.invalid\/[^"?]+"/g,m=>'src="'+embed(m.slice(5,-1))+'"');
const css=['src/v21/arcade.css','src/v24/polish.css','src/v35/integration.css','src/v36/design.css','src/v37/repair.css'].map(p=>fs.readFileSync(path.join(root,p),'utf8')).join('\n');
const doc=`<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><style>${css}
body{background:radial-gradient(ellipse at 50% 0%,#273355,#07101b 75%)!important;color:#f6ebd6!important;font-family:Inter,system-ui,sans-serif;padding:26px;margin:0}
.v36-draft-shell{max-width:1550px}.a-card{width:100%;margin:0}.a-card .v21-face{width:100%}.v36-draft-face .a-card{width:100%!important}.preview-note{color:#d5c7b1;font-size:12px;margin:0 0 15px}
</style></head><body class="v37-stable v25-app v24-app v22-app v21-app arena-v10 arena-v11"><p class="preview-note">KI ARENA V37 — Rendu isolé du composant draft et de trois cartes du catalogue; pas une capture de navigation</p>${html}</body></html>`;
const target=process.argv[2]||'/mnt/data/KI_ARENA_V37_DRAFT_APERCU_ISOLE.html';fs.writeFileSync(target,doc);console.log('wrote',target,'length',doc.length);
