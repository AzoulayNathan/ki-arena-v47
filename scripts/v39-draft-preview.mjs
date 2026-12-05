import fs from 'fs';import path from 'path';
import {createRun25} from '../src/v25/new-run.js';
import {ensureDraft} from '../src/v20/engine.js';
import {draftMarkup22} from '../src/v22/views.js';
const base=path.resolve(import.meta.dirname,'..');
globalThis.document??={baseURI:'http://kiarena.invalid/',addEventListener(){}};
const r=createRun25(['DB','NARUTO']);ensureDraft(r);
const css=[...fs.readFileSync(path.join(base,'index.html'),'utf8').matchAll(/<link rel="stylesheet" href="\.\/([^"?]+)"/g)].map(x=>fs.readFileSync(path.join(base,x[1]),'utf8')).join('\n');
const html=`<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><style>${css}</style><style>
 body.v37-stable{margin:0!important;background:radial-gradient(ellipse at center,#182a4b,#081324 85%)!important;color:#f8eedc!important;font-family:Inter,Arial,sans-serif!important;overflow:auto!important}
 #preview{max-width:1450px;margin:0 auto;padding:24px}
 .v39-draft-screen>.v22-screen-head{margin:0 0 15px!important}
 .v39-draft-body .v22-card-pick{container-type:inline-size}
 .v39-draft-body .v19-face.v21-face{container-type:inline-size}
 </style></head><body class="arena-v10 arena-v11 v19-app v21-app v25-app v37-stable"><main id="preview">${draftMarkup22(r,'')}</main></body></html>`;
const file=path.join(base,'previews','V39_DRAFT.html');fs.writeFileSync(file,html);console.log(file,html.length,r.offers.map(x=>[x.kind,x.id,x.disabled,x.revealed]));
