import {registry25,WORLDS25,RARITIES7} from '../src/v25/catalog.js';
import {cardMarkup21} from '../src/v21/cards.js';
import fs from 'fs';import path from 'path';
const base=path.resolve(import.meta.dirname,'..');
globalThis.document??={baseURI:'http://kiarena.invalid/',addEventListener(){}};
const c=registry25(WORLDS25),found={};
for(const rarity of RARITIES7){const x=c.heroes.filter(h=>h.rarity7===rarity);found[rarity]=x.find(h=>/assets\/v2[78]\/portraits/.test(h.portrait))||x[2];}
// Show actual faces from the active V39 registry, including all editions.
const names={common:'COMMUNE',uncommon:'PEU COMMUNE',rare:'RARE',super_rare:'SUPER RARE',epic:'ÉPIQUE',legendary:'LÉGENDAIRE',divine:'DIVINE'};
const index=fs.readFileSync(path.join(base,'index.html'),'utf8'),refs=[...index.matchAll(/<link rel="stylesheet" href="\.\/([^"?]+)"/g)].map(x=>x[1]);
const css=refs.map(x=>fs.existsSync(path.join(base,x))?fs.readFileSync(path.join(base,x),'utf8'):'').join('\n');
const cards=RARITIES7.map((r,i)=>`<section class="preview-slot"><h3>${names[r]}</h3><div class="a-card studio">${cardMarkup21(found[r],{seed:'PREVIEW39',skin:i===0?'black':i===1?'white':i===6?'white':'gold'})}</div><p>${found[r].name} · ${found[r].form}</p><small>${found[r].effects.length} effet${found[r].effects.length>1?'s':''} · ${i===6?'édition blanche':i===1?'édition blanche':i===0?'édition noire':'édition spéciale'}</small></section>`).join('');
const html=`<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><style>${css}</style><style>
 body.v37-stable{margin:0!important;background:radial-gradient(ellipse at center,#1d3056,#07111f 85%)!important;color:#f8eedc!important;font-family:Inter,Arial,sans-serif!important;overflow:auto!important}
 #preview{max-width:1540px;margin:0 auto;padding:34px 30px 45px;display:block}
 .pv-title{font:900 34px Inter,Arial,sans-serif;letter-spacing:-.02em;color:#ffdd9c;margin:0 0 8px}
 .pv-sub{font-size:15px;opacity:.8;margin:0 0 24px}
 .pv-grid{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:18px;align-items:start}
 .preview-slot{min-width:0!important;display:flex;flex-direction:column;align-items:center;gap:8px}
 .preview-slot h3{margin:0;font:900 13px Inter,sans-serif;color:#fbe2b5;text-transform:uppercase;white-space:nowrap}
 .preview-slot>.a-card{width:100%!important;max-width:188px!important;display:block!important;aspect-ratio:2/3!important;container-type:inline-size}
 .preview-slot .v19-face.v21-face{display:block!important;width:100%!important;height:100%!important;box-sizing:border-box!important;container-type:inline-size}
 .preview-slot p{font-size:12px;line-height:1.35;color:#e3e9f2;text-align:center;margin:0;min-height:32px}
 .preview-slot small{font-size:11px;color:#bfd0e4;text-align:center}
 @media(max-width:820px){.pv-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}}
 </style></head><body class="arena-v10 arena-v11 v19-app v21-app v25-app v37-stable"><main id="preview"><h1 class="pv-title">KI ARENA · V39</h1><p class="pv-sub">Sept raretés · cartes réelles du catalogue · éditions noire, blanche et spéciale</p><div class="pv-grid">${cards}</div></main></body></html>`;
const p=path.join(base,'previews','V39_CARTES.html');fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,html,'utf8');console.log(p,refs.length,'css',css.length,'size',html.length);
