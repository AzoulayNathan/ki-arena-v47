import {RECOVERED_ART} from '../v47/recovered-art.js';
import {APPROVED_ART} from '../v44/approved-art.js';
import {OBJECT_ART} from '../v43/object-art.js';
export const artRecord43=g=>APPROVED_ART[g?.id]||RECOVERED_ART[g?.id]||OBJECT_ART[g?.id]||null;
export const gearArt40=g=>artRecord43(g)?.path||'assets/v43/missing-object.webp';
export const artStatus43=g=>artRecord43(g)?.status||'MISSING';
export const artCaption43=g=>({LOCAL_SUBJECT_REVIEWED:'Extrait local : sujet visible, provenance et droits à confirmer.',EDITORIAL_ATLAS_COMPOSITION:'Illustration éditoriale provisoire : composition issue d’un atlas, non canonique.',EDITORIAL_FRUIT_NOT_CANON:'Interprétation originale provisoire du fruit, non canonique.',SOURCE_CANDIDATE_LOCAL:'Image candidate récupérée, correspondance examinée ; droits à confirmer.',ORIGINAL_DESIGNED:'Illustration locale originale, non canonique.',SOURCE_APPROVED:'Image importée après validation du sujet et de la licence.'})[artStatus43(g)]||'Illustration manquante.';
