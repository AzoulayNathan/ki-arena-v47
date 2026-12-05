const GEAR_BOOSTS={
  arme:{atk:[4,6,8,10,13,16,20],hp:[0,0,0,0,2,3,5],speed:[0,0,1,1,2,3,4]},
  armure:{atk:[0,0,0,1,1,2,3],hp:[6,8,11,14,18,22,28],speed:[0,0,0,0,1,1,2]},
  outil:{atk:[0,1,2,3,4,5,6],hp:[2,3,4,5,7,9,11],speed:[1,2,3,4,5,6,8]},
  consommable:{atk:[0,0,0,0,0,0,0],hp:[0,0,0,0,0,0,0],speed:[0,0,0,0,0,0,0]}
};
const GEAR_KEYWORDS={
  speed:/(?:rapid|vitesse|speed|eclair|flash|leger|l[ée]ger|agile|faucon|wing|aile|soru|shunpo|zoom|rocket|godspeed|kanmuru|sonic|swift)/i,
  hp:/(?:armure|bouclier|casque|plastron|gantelet|gant|cape|manteau|tunique|cuirasse|barriere|coeur|coeur|talisman|amulette|bracelet|bandage|baume|soin|senzu|graine|ration|medkit|veste)/i,
  atk:/(?:epee|épée|katana|sabre|lame|hache|marteau|masse|canon|fusil|pistolet|revolver|blaster|arc|arbalete|arbalète|lance|dague|couteau|griff|claw|gun|rifle|sniper|yoroi|hallebarde)/i
};
const BOOST_EFFECT_WEIGHTS={
  echo:{atk:3,speed:1},pierce:{atk:3},shatter:{atk:2},barrage:{atk:2,speed:1},bleed:{atk:2},sever:{atk:2},retaliate:{atk:1,hp:1},mark:{atk:1,speed:2},haste:{speed:3},ward:{hp:3},cover:{hp:2},mend:{hp:2},aid:{hp:1},weaken:{speed:1},slow:{speed:1},silence:{speed:1},leech:{atk:1,hp:1},stun:{atk:1,speed:1}
};
const OP_INFO={
  ward:['Garde lunaire','Bouclier de 14 % des PV max au départ.','opening','guard'],
  cover:['Protection tactique','Bouclier de 14 % des PV max à l’allié le plus fragile.','opening','bridge'],
  bastion:['Front uni','Toute l’équipe gagne un léger bouclier au départ.','opening','guard'],
  retaliate:['Riposte prête','Après avoir subi un coup, renvoie des dégâts une fois.','pressure','slash'],
  mend:['Second souffle','Au round 2, récupère une partie de ses PV max.','rhythm','restore'],
  aid:['Renfort vital','Soigne l’allié le plus blessé une fois.','opening','aid'],
  purify:['Clarté','Nettoie un malus et stabilise un allié.','resolve','purify'],
  rally:['Élan partagé','Renforce l’attaque d’un allié clé.','opening','flare'],
  echo:['Frappe vive','Déclenche un second impact léger après son action.','assault','lance'],
  pierce:['Brèche','La prochaine attaque traverse une partie du bouclier.','assault','reticle'],
  leech:['Ponction','Récupère des PV après un coup réussi.','assault','siphon'],
  mark:['Cible marquée','Prépare la prochaine cible prioritaire.','opening','reticle'],
  weaken:['Pression','Affaiblit un adversaire pendant 2 rounds.','assault','bind'],
  silence:['Verrou','Suspend la prochaine capacité adverse.','opening','sigil'],
  slow:['Frein','Réduit la vitesse adverse pendant 2 rounds.','assault','orbit'],
  haste:['Accélération','Gagne de la vitesse pendant 2 rounds.','opening','dash']
};
function minor(h){
  const role=String(h.strategyRole||'').toLowerCase();
  const name=String(h.name||'').toLowerCase();
  const stats={atk:h.attack||0,hp:h.maxHp||0,speed:h.speed||0};
  const seed=[...String(h.person||h.id)].reduce((n,c)=>n+c.charCodeAt(0),0)+(h.rank||0);
  const seededBuckets=['tactic','speed','striker','control','tank','support'];
  let bucket=seededBuckets[seed%seededBuckets.length];
  if(stats.speed>=130&&stats.speed>=stats.atk*.85)bucket='speed';
  else if(stats.atk>=250&&stats.atk>=stats.speed*1.45)bucket='striker';
  else if(stats.hp>=720&&stats.hp>=stats.atk*2.6)bucket='tank';
  else if(/support|soin|soutien|médec|medic/.test(role))bucket='support';
  else if(/contr|magi|myst|tech|strat/.test(role))bucket='control';
  const iconicSupport=/bulma|komugi|leorio|sakura|chopper|farnese|schierke|tonio|josuke/.test(name);
  const iconicCarry=/goku|vegeta|luffy|gon|guts|jotaro|naruto|killua|zoro|sasuke/.test(name);
  const iconicControl=/dio|madara|itachi|hisoka|griffith|meruem|crocodile|cell|frieza/.test(name);
  if(iconicSupport)bucket='support';
  else if(iconicCarry)bucket='striker';
  else if(iconicControl)bucket='control';
  let pool=ROLE_HINTS[bucket]||ROLE_HINTS.tactic;
  if(iconicSupport)pool=['mend','aid','purify','rally'];
  else if(iconicCarry)pool=['echo','pierce','haste','leech'];
  else if(iconicControl)pool=['weaken','silence','slow','mark'];
  const op=pool[seed%pool.length];
  const info=OP_INFO[op]||OP_INFO.echo;
  return [{key:h.id+':v40:talent',type:'tactic24',op,name:info[0],description:info[1],trigger:info[2],strength:.9,limit:1,visual:info[3],origin:'V40_MINOR',editorialRole:bucket}];
}
function rarityIndex(r){return Math.max(0,RARITIES.indexOf(r?.rarity7||r?.rarity||'common'));}
export function gearBaseBoosts(g){
  const idx=rarityIndex(g),cat=GEAR_BOOSTS[g.category]||GEAR_BOOSTS.outil,base={atk:cat.atk[idx]||0,hp:cat.hp[idx]||0,speed:cat.speed[idx]||0};
  const name=String(g?.name||'');
  if(g.category==='consommable')return {...base};
  if(GEAR_KEYWORDS.speed.test(name))base.speed+=idx>=2?2:1;
  if(GEAR_KEYWORDS.hp.test(name))base.hp+=idx>=3?3:2;
  if(GEAR_KEYWORDS.atk.test(name))base.atk+=idx>=3?2:1;
  for(const e of g.effects||[]){const w=BOOST_EFFECT_WEIGHTS[e.op]||BOOST_EFFECT_WEIGHTS[e.type]||null;if(!w)continue;base.atk+=(w.atk||0);base.hp+=(w.hp||0);base.speed+=(w.speed||0);}
  if(g.isDevilFruit){base.atk+=Math.ceil((idx+1)*0.8);base.hp+=Math.ceil((idx+1)*0.8);base.speed+=Math.ceil((idx+1)*0.6);}
  if(g.category==='armure')base.speed=Math.max(0,base.speed);
  base.atk=Math.min(base.atk,30);base.hp=Math.min(base.hp,34);base.speed=Math.min(base.speed,22);
  return base;
}
export function gearBoostSummary(g){const b=gearBaseBoosts(g),parts=[];if(b.atk)parts.push(`ATQ +${b.atk} %`);if(b.hp)parts.push(`PV +${b.hp} %`);if(b.speed)parts.push(`VIT +${b.speed} %`);return parts;}
function withGearStats(g){const boosts=gearBaseBoosts(g);return {...g,...boosts,baseBoosts:boosts,boostSummary:gearBoostSummary(g)};}

