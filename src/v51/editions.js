// Separate collection editions from the seven gameplay rarities.
export const FINISHES=['black','white','gold','ultimate','infinite'];
export const EDITION_LABEL={black:'Noire',white:'Blanche',gold:'Spéciale',ultimate:'Ultimate',infinite:'Infini'};
export const normalizeFinish=f=>f==='special'?'gold':f==='infinity'||f==='infini'?'infinite':FINISHES.includes(f)?f:'black';
export function finishFromRoll(n){if(!Number.isInteger(n)||n<0||n>999)throw RangeError('Tirage édition invalide');return n<1?'infinite':n<11?'ultimate':n<111?'gold':n<556?'black':'white';}
export const finishMultiplier=f=>({gold:1.1,ultimate:1.2,infinite:1.3}[normalizeFinish(f)]||1);
export const gearMultiplier=f=>({white:1.04,gold:1.12,ultimate:1.2,infinite:1.3}[normalizeFinish(f)]||1);
