import {equipmentEffects36,GEAR_SLOTS_V36} from '../v25/effects-v36.js';
/** The native relic behavior remains the first ability. Extra abilities are the
 * same executable tactic24 effects used by weapons, only for seven-tier cards. */
export function relicSupportEffects36(relic){
  const slots=GEAR_SLOTS_V36[relic.rarity7]||1;
  if(slots===1)return [];
  return equipmentEffects36({...relic,category:'outil',catalogVersion:25}).slice(0,slots-1)
    .map((effect,i)=>({...effect,key:'relic:'+relic.id+':v36:'+i,name:relic.name+' · '+effect.name}));
}
export function relicCardEffects36(relic){
  const primary={key:'relic:'+relic.id+':primary',type:relic.type,name:relic.name,op:relic.params?.op||relic.type,description:relic.text||'',trigger:'relic',origin:'RELIC_BASE_ABILITY'};
  return [primary,...relicSupportEffects36(relic)];
}
