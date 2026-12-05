import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {registry25,RARITIES7} from '../src/v25/catalog.js';
import {cardMarkup21} from '../src/v21/cards.js';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
globalThis.document={baseURI:'http://kiarena.invalid/'};
const reg=registry25(['DB','HXH','NARUTO','ONEPIECE','JOJO','BERSERK']);
const samples=RARITIES7.map((r,i)=>{
 const pool=reg.heroes.filter(h=>h.rarity7===r&&h.portrait&&fs.existsSync(path.join(root,h.portrait))&&h.effects.length===i);
 return pool.find(h=>/goku|naruto|luffy|killua|jotaro|guts|vegeta|sasuke|gon|piccolo|kurapika|griffith|meruem/i.test(h.name))||pool[0];
});
const names={'common':'Commune','uncommon':'Peu commune','rare':'Rare','super_rare':'Super rare','epic':'Épique','legendary':'Légendaire','divine':'Divine'};
const mime=p=>p.endsWith('.png')?'image/png':p.endsWith('.svg')?'image/svg+xml':p.endsWith('.jpg')?'image/jpeg':'image/webp';
function embed(html){return html.replace(/src="http:\/\/kiarena\.invalid\/([^"?]+)"/g,(m,p)=>{const file=path.join(root,decodeURIComponent(p));return fs.existsSync(file)?'src="data:'+mime(p)+';base64,'+fs.readFileSync(file).toString('base64')+'"':m;});}
const css=['src/v21/arcade.css','src/v24/polish.css','src/v35/integration.css','src/v36/design.css','src/v37/repair.css'].map(p=>fs.readFileSync(path.join(root,p),'utf8')).join('\n');
const cards=samples.map(h=>`<div class="demo"><div class="demo-title">${names[h.rarity7]}</div><article class="a-card studio is-clickable is-small">${embed(cardMarkup21(h,{seed:'ARENA',edition:'black'}))}</article><div class="demo-foot">${h.name} — ${h.form} · ${h.effects.length} effets</div></div>`).join('');
const html=`<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"/><style>${css}
body{background:radial-gradient(ellipse at 50% 0%,#263659,#070e1c 75%)!important;color:#f7ecdb!important;margin:0;padding:40px 32px;font-family:system-ui,sans-serif}
.preview-head{text-align:center;margin:0 auto 36px;max-width:900px}.preview-head h1{font:800 40px Georgia,serif;color:#f4d396;margin:0 0 12px}.preview-head p{margin:0;color:#ced7e5}
.demo-grid{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:16px;max-width:1620px;margin:0 auto}.demo{min-width:0;background:#111b30;border:1px solid #e6bb7444;padding:10px;border-radius:16px;display:grid;gap:12px;align-content:start}.demo-title{text-align:center;font-weight:800;font-size:13px;color:#ffdfaa}.demo .a-card{width:100%!important;max-width:none!important;margin:0!important;position:relative!important}.demo-foot{font-size:10px;color:#c5d3e2;line-height:1.35;min-height:40px}
@media(max-width:900px){.demo-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}@media(max-width:530px){.demo-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
</style></head><body class="v37-stable v25-app v24-app v22-app v21-app arena-v10 arena-v11"><div class="preview-head"><h1>KI ARENA · Cartes V37</h1><p>Prévisualisation des vrais composants de cartes — sept raretés, tailles de collection et portraits du catalogue</p></div><div class="demo-grid">${cards}</div></body></html>`;
const outfile=process.argv[2]||path.join(root,'docs','APERÇU_CARTES_V37_ISOLE.html');fs.mkdirSync(path.dirname(outfile),{recursive:true});fs.writeFileSync(outfile,html);
console.log('wrote preview',outfile, samples.map(h=>h.name+' '+h.rarity7));
