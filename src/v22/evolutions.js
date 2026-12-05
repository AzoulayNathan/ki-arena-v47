import {registry} from '../v20/catalog.js';
import {EVOLUTION_MAP} from './evolution-map.js';

function bareId(cardId){
 const s=String(cardId||'');
 const i=s.indexOf(':');
 return i>=0?s.slice(i+1):s;
}
function power(h){return (h?.attack||0)+(h?.maxHp||0)+(h?.speed||0);}

/** XP progression shared with original KI ARENA: wins 2/5/9/14, level max 5, +10% per earned level. */
export function applyCombatProgression22(r,played){
 const c=registry(r.worlds,r.statsMode,r.catalogVersion||null);
 const levelUps=[],evolutions=[];
 for(const uid of played){
  const u=r.units.find(x=>x.uid===uid);
  if(!u)continue;
  u.wins=(u.wins||0)+1;
  const prevLevel=Math.min(5,u.level||1);
  const nextLevel=Math.max(prevLevel,1+[2,5,9,14].filter(n=>u.wins>=n).length);
  const ratio=u.hp>0&&u.maxHp?u.hp/u.maxHp:1;
  if(nextLevel>prevLevel){
   const factor=Math.pow(1.1,nextLevel-prevLevel);
   u.attack=Math.max(1,Math.round(u.attack*factor));
   u.maxHp=Math.max(1,Math.round(u.maxHp*factor));
   u.speed=Math.max(1,Math.round(u.speed*factor));
   u.hp=Math.max(1,Math.min(u.maxHp,Math.round(u.maxHp*ratio)));
   levelUps.push({uid:u.uid,cardId:u.cardId,name:u.name||c.byId.get(u.cardId)?.name||u.cardId,level:nextLevel});
  }
  u.level=nextLevel;
  const evo=tryEvolveUnit(r,u,c);
  if(evo)evolutions.push(evo);
 }
 r.levelUps=levelUps;
 r.evolutions=evolutions;
 return {levelUps,evolutions};
}

export function tryEvolveUnit(r,u,c=registry(r.worlds,r.statsMode,r.catalogVersion||null)){
 const bare=bareId(u.cardId);
 const edge=EVOLUTION_MAP[bare];
 if(edge==null)return null; // ceiling or unknown — keep leveling
 // Reject synthetic graph edges which change the recruit into an unrelated person.
 if(!edge?.to||edge.samePerson!==true)return null;
 // A former level-six evolution now unlocks at the level-five mastery milestone (14 wins).
 const ready=edge.levelRequired>=6?(u.wins||0)>=14:(u.level||1)>=(edge.levelRequired||2);
 if(!ready)return null;
 const hero=c.byId.get(u.cardId);
 if(!hero)return null;
 const targetId=hero.universe+':'+edge.to;
 const target=c.byId.get(targetId);
 if(!target)return null;
 if(power(target)<=power(hero))return null;
 // Form upgrades must stay within the same canonical identity and be genuine power ups.
 if(!hero.person||target.person!==hero.person)return null;
 const from={cardId:u.cardId,name:u.name||hero.name,level:u.level};
 const finish=u.finish||'black';
 const ratio=u.hp>0&&u.maxHp?u.hp/u.maxHp:1;
 u.cardId=target.id;
 u.name=target.name;
 u.person=target.person;
 // Do not discard hard-earned combat levels or special-finish bonuses on transformation.
 const finishScale=(finish==='gold'?1.1:1)*Math.pow(1.1,Math.max(0,(u.level||1)-1));
 u.attack=Math.max(u.attack,Math.round(target.attack*finishScale));
 u.maxHp=Math.max(u.maxHp,Math.round(target.maxHp*finishScale));
 u.speed=Math.max(u.speed,Math.round(target.speed*finishScale));
 // Keep the earned level and total wins across a form upgrade.
 u.finish=finish;
 u.hp=Math.max(1,Math.min(u.maxHp,Math.round(u.maxHp*ratio)));
 return {uid:u.uid,from:from.cardId,fromName:from.name,to:target.id,toName:target.name,finish};
}
