import {RECOVERED_ART} from '../v47/recovered-art.js';
import {APPROVED_ART} from '../v44/approved-art.js';
import {OBJECT_ART} from '../v43/object-art.js';
import {EQUIPMENT_ART_V30} from '../v30/equipment-art.js';
import {GEAR_ART_OVERRIDES} from '../v51/gear-art-overrides.js';

const PLACEHOLDER=/v44\/original|missing-object|v22\/equipment\/|\.svg(\?|$)/i;
const isPlaceholder=rec=>{
  if(!rec?.path)return true;
  if(PLACEHOLDER.test(String(rec.path)))return true;
  const st=String(rec.status||'');
  return st==='ORIGINAL_DESIGNED'||st==='MISSING'||st==='PLACEHOLDER'||st==='STUB';
};

/** Prefer real scrapes (overrides / equipment V30 / reviewed) over geometric ORIGINAL_DESIGNED stubs. */
export function artRecord43(g){
  if(!g)return null;
  const id=g.id;
  const override=GEAR_ART_OVERRIDES?.[id];
  if(override&&!PLACEHOLDER.test(override))return {path:override,status:'SOURCE_APPROVED'};
  const approved=APPROVED_ART[id];
  if(approved&&!isPlaceholder(approved))return approved;
  const recovered=RECOVERED_ART[id];
  if(recovered&&!isPlaceholder(recovered))return recovered;
  const v30=EQUIPMENT_ART_V30[id]||EQUIPMENT_ART_V30[String(id||'').split(':').pop()];
  if(v30&&!PLACEHOLDER.test(v30))return {path:v30,status:'SOURCE_APPROVED'};
  const oa=OBJECT_ART[id];
  if(oa&&!isPlaceholder(oa))return oa;
  if(g.portrait&&!PLACEHOLDER.test(String(g.portrait))&&!String(g.portrait).includes('missing'))
    return {path:g.portrait,status:g.artStatus||'CANDIDATE'};
  // Last resort while scrap runs — never preferred once a real path exists.
  if(oa?.path)return oa;
  return null;
}
export const gearArt40=g=>artRecord43(g)?.path||'';
export const artStatus43=g=>artRecord43(g)?.status||'MISSING';
export const artCaption43=g=>({LOCAL_SUBJECT_REVIEWED:'Extrait local : sujet visible, provenance et droits à confirmer.',EDITORIAL_ATLAS_COMPOSITION:'Illustration éditoriale provisoire : composition issue d’un atlas, non canonique.',EDITORIAL_FRUIT_NOT_CANON:'Interprétation originale provisoire du fruit, non canonique.',SOURCE_CANDIDATE_LOCAL:'Image candidate récupérée, correspondance examinée ; droits à confirmer.',ORIGINAL_DESIGNED:'Illustration locale originale, non canonique.',SOURCE_APPROVED:'Image importée après validation du sujet et de la licence.'})[artStatus43(g)]||'Illustration manquante.';
