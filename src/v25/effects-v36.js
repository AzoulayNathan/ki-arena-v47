import {heroEffects28,equipmentEffects28} from '../v28/effects.js';
// V36 seven-rarity effect slots. The battle engine consumes the same tactic24 ops
// as V28; no paper-only skills are injected into the original modes.
export const HERO_SLOTS_V36={common:1,uncommon:1,rare:2,super_rare:3,epic:4,legendary:5,divine:6};
export const GEAR_SLOTS_V36={common:1,uncommon:1,rare:2,super_rare:2,epic:3,legendary:3,divine:4};
const EXTRA={
 ward:['Bouclier','Gagne un bouclier de 14 % PV max.','opening'],
 haste:['Accélération','Augmente la VIT de 18 % pendant 2 rounds.','opening'],
 retaliate:['Riposte','Renvoie 24 % ATQ au prochain coup.','pressure'],
 weaken:['Faiblesse','Réduit l’ATQ ennemie de 18 % pendant 2 rounds.','assault'],
 expose:['Exposition','La cible subit 18 % de dégâts supplémentaires pendant 2 rounds.','assault'],
 pierce:['Perce-garde','Ignore 45 % du bouclier de la cible.','assault'],
 mark:['Traque','Marque l’ennemi le plus vulnérable.','assault'],
 mend:['Second souffle','Récupère 11 % des PV max.','rhythm'],
 shatter:['Fracture','Brise la garde adverse.','assault'],
 cover:['Protection','Bouclier à un allié blessé.','opening'],
 echo:['Frappe écho','Un second impact à 36 % ATQ.','assault'],
 rally:['Assistance','Augmente l’ATQ d’un allié.','opening']
};
function expand(card,initial,slots,gear=false){
  const out=initial.slice(0,slots).map((e,i)=>({...e,key:`${card.id}:v36:${i}`}));
  const pools=card.universe==='DB'?['echo','haste','ward','shatter','pierce','mark']:card.universe==='HXH'?['mark','haste','retaliate','weaken','mend','cover']:card.universe==='NARUTO'?['echo','mark','haste','cover','pierce','ward']:card.universe==='ONEPIECE'?['shatter','echo','mark','mend','retaliate','cover']:card.universe==='JOJO'?['mark','weaken','retaliate','expose','ward','pierce']:['retaliate','shatter','ward','weaken','pierce','mend'];
  const ops=gear?(card.category==='armure'?['ward','cover','retaliate','mend']:card.category==='consommable'?['mend','cover','haste','ward']:['pierce','mark','echo','shatter']):pools;
  for(const op of ops){if(out.length>=slots)break;if(out.some(e=>e.op===op))continue;const [name,description,trigger]=EXTRA[op];out.push({key:`${card.id}:v36:${out.length}`,type:'tactic24',op,trigger,name,description,strength:1.04,limit:trigger==='rhythm'?2:1,visual:'sigil',origin:'V36_REUSABLE_TACTIC'});}
  return out.slice(0,slots);
}
export function characterEffects36(c){
  if(c.catalogVersion!==25)return c.effects||[];
  const slots=HERO_SLOTS_V36[c.rarity7]??c.effectSlots7??1;
  if(!slots)return [];
  if(c.rarity7==='common'){
    const op=({DB:'ward',HXH:'mark',NARUTO:'haste',ONEPIECE:'cover',JOJO:'weaken',BERSERK:'retaliate'})[c.universe]||'ward';
    const [name,description,trigger]=EXTRA[op];
    return [{key:`${c.id}:common:talent`,type:'tactic24',op,trigger,name:`Instinct · ${name}`,description:`${description} (efficacité réduite à 55 %).`,strength:.55,limit:1,visual:'sigil',origin:'V39_COMMON_MINOR'}];
  }
  const source=heroEffects28({...c,rarity:slots>=5?'legendary':slots===4?'epic':slots===3?'rare':slots===2?'uncommon':'common'});
  return expand(c,source,slots,false);
}
export function equipmentEffects36(g){
  if(g.catalogVersion!==25)return g.effects||[];
  const slots=GEAR_SLOTS_V36[g.rarity7]??g.effectSlots7??1;
  const source=equipmentEffects28({...g,rarity:slots>=3?'legendary':slots===2?'rare':'common'});
  return expand(g,source,slots,true);
}
