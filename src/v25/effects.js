import {characterEffects36,equipmentEffects36} from './effects-v36.js';
export const characterEffects25=characterEffects36;
export const equipmentEffects25=equipmentEffects36;
/** Special gear amplifies numeric effect strength once, never duration/charges/control chance. */
export function boostEquipment25(g){if(g.specialApplied)return g;const heal=g.heal?Math.round(g.heal*1.1):0;return {...g,heal,specialApplied:true,effects:(g.effects||equipmentEffects25(g)).map(e=>({...e,...(e.type==='tactic24'?{strength:1.1}:{}),...Object.fromEntries(['amount','multiplier','damageRatio'].filter(k=>typeof e[k]==='number').map(k=>[k,e.type==='instant_heal'?heal/100:Number((e[k]*1.1).toFixed(4))])),description:e.type==='instant_heal'?'Soin immédiat de '+heal+' % des PV max. Usage unique.':e.description+' Dorée : intensité numérique +10 % ; durée et usages conservés.'}))};}
