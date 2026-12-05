import {OBJECT_ART} from '../v43/object-art.js';
export const artRecord43=g=>OBJECT_ART[g?.id]||null;
export const gearArt40=g=>artRecord43(g)?.path||'assets/v43/missing-object.webp';
export const artStatus43=g=>artRecord43(g)?.status||'MISSING';
export const artCaption43=g=>'';
