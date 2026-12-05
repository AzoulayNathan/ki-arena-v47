import {OBJECT_ART} from '../v43/object-art.js';
export const artRecord43=g=>OBJECT_ART[g?.id]||null;
export const gearArt40=g=>artRecord43(g)?.path||'assets/v43/missing-object.webp';
export const artStatus43=g=>artRecord43(g)?.status||'MISSING';
export const artCaption43=g=>({LOCAL_SUBJECT_REVIEWED:'Extrait local : sujet visible, provenance et droits à confirmer.',EDITORIAL_ATLAS_COMPOSITION:'Illustration éditoriale provisoire : composition issue d’un atlas, non canonique.',EDITORIAL_FRUIT_NOT_CANON:'Interprétation originale provisoire du fruit, non canonique.',SOURCE_APPROVED:'Image importée après validation du sujet et de la licence.',SOURCED_STRONG:'Image sourcée forte après validation sujet + licence (pas une preuve canon absolue).',NEEDS_REVIEW:'Candidat trouvé : validation manuelle requise.',MISSING:'Illustration manquante.',ORIGINAL_DESIGNED:'Illustration originale dédiée (objet non canon / design jeu).'})[artStatus43(g)]||'Illustration manquante.';
