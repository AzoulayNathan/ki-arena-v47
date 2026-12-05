export const PROFILES={"punch": ["Impact martial", "#ffb96a", 580], "heavy": ["Coup écrasant", "#ff8645", 850], "slash": ["Entaille de lame", "#e9efff", 720], "projectile": ["Projectile balistique", "#ffd993", 680], "beam": ["Rayon concentré", "#56cfff", 1050], "multi": ["Rafale / impacts réels", "#ffb376", 640], "blast": ["Explosion énergétique", "#ff793f", 950], "critical": ["Coup critique", "#ffe478", 850], "counter": ["Contre-attaque", "#ffce8b", 700], "heal": ["Soin vital", "#67f6a0", 850], "shield": ["Bouclier cristallin", "#65d7ff", 780], "buff": ["Renforcement", "#f9d66d", 800], "control": ["Entrave", "#b095ff", 820], "dot": ["Dégâts persistants", "#eb8a92", 630], "aura": ["Éveil", "#e5b3ff", 1200], "revive": ["Résurrection", "#b3ffaf", 1150], "ko": ["K.O. / dissipation", "#ff6d75", 1000], "low": ["Alerte PV faibles", "#ff535e", 600], "weapon": ["Activation équipement", "#ffd684", 720], "combat": ["Entrée en combat", "#ffd1a0", 1150], "boss": ["Éveil du boss", "#ff305b", 1400], "fire": ["Brûlure / flammes", "#ff7332", 850], "poison": ["Venin", "#a5ef4c", 900], "bleed": ["Hémorragie", "#ed3858", 710], "freeze": ["Gel / ralentissement", "#a6e8ff", 850], "chain": ["Chaînes / ligature", "#c5b5e9", 900], "gravity": ["Gravité", "#aa82ff", 1000], "silence": ["Sceau du silence", "#dca1ff", 850], "mark": ["Marque / ciblage", "#ffda7c", 750], "fracture": ["Fracture du bouclier", "#77ddff", 780], "drain": ["Absorption", "#d65dcb", 1000], "cleanse": ["Purification", "#f0ffda", 900], "haste": ["Accélération", "#64fff1", 760], "dodge": ["Esquive", "#b9efff", 650], "lightning": ["Foudre", "#e9eaff", 900], "vortex": ["Vortex", "#bc83ff", 1000], "summon": ["Invocation / clones", "#dbadff", 1050], "time": ["Distorsion temporelle", "#b1c8ff", 1100], "execute": ["Exécution", "#ff526e", 1050], "transfer": ["Transfert de protection", "#68e8ef", 900], "team": ["Aura collective", "#ffe39c", 950], "stealth": ["Voile / mirage", "#8ba6cd", 880], "icebreak": ["Éclats de glace", "#b9f1ff", 720], "eclipse": ["Éclipse", "#bd65d9", 1200], "ricochet": ["Ricochet", "#ffc08c", 700], "water": ["Vague / eau", "#4bd9ee", 1000], "wind": ["Rafale de vent", "#cae9e5", 850], "earth": ["Rupture du sol", "#d9a171", 980], "metal": ["Choc métallique", "#d6e0e9", 750], "spirit": ["Âme / énergie spirituelle", "#d6a5ff", 1000], "thread": ["Fils tranchants", "#f8c3d6", 850], "kick": ["Coup de pied circulaire", "#ffc99c", 650], "uppercut": ["Uppercut / projection", "#ffd481", 780], "rush": ["Charge fulgurante", "#a9eaff", 690], "sweep": ["Balayage bas", "#f6a98a", 690]};
export const OPS={"ward": "shield", "cover": "shield", "bastion": "shield", "guardian": "shield", "counter_domain": "shield", "astral_guard": "shield", "mend": "heal", "aid": "heal", "rescue": "heal", "chorus": "team", "inspire": "team", "rallying": "team", "resonance": "team", "team_buff": "team", "team_shield": "team", "purify": "cleanse", "cleanse": "cleanse", "disperse": "cleanse", "rupture": "fracture", "shatter": "fracture", "magnetize": "fracture", "burn": "fire", "expose": "mark", "mark": "mark", "omen": "mark", "weaken": "chain", "chain_jail": "chain", "slow": "freeze", "rally": "buff", "fury": "buff", "blood_oath": "buff", "overclock": "buff", "haste": "haste", "provoke": "vortex", "retaliate": "counter", "rebuke": "counter", "leech": "drain", "drain": "drain", "siphon": "drain", "devour": "drain", "lifesteal": "drain", "soul_swap": "drain", "pierce": "slash", "soul_cut": "slash", "silence": "silence", "echo": "multi", "barrage": "multi", "reverberation": "multi", "transfer": "transfer", "poison": "poison", "venom_bloom": "poison", "contagion": "poison", "bleed": "bleed", "t27_bleed": "bleed", "veil": "stealth", "mirror_step": "stealth", "stasis": "time", "fate_rewrite": "time", "time_accel": "time", "torment": "eclipse", "eclipse": "eclipse", "t27_torment": "eclipse", "sever": "execute", "execute": "execute", "finisher": "execute", "sacrifice": "execute", "ricochet": "ricochet", "lifebloom": "revive", "gravity": "gravity", "nova": "blast", "storm": "lightning", "thread_bind": "thread"};

const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const hash=s=>[...String(s)].reduce((a,c)=>Math.imul(a^c.charCodeAt(0),16777619)>>>0,2166136261);
const names=[
 ['beam',/kamehameha|galick|garlic|final flash|masenko|makank|getsuga|rayon|beam|special beam|canon.*energie/],
 ['lightning',/chidori|raikiri|kanmuru|godspeed|foudre|eclair|lightning|thunder/],
 ['fire',/katon|amaterasu|flamme|fire|brulure|incendie/],
 ['water',/suiton|water|vague|tsunami|aquatique/],
 ['wind',/futon|rasenshuriken|tornade|wind|tempete de vent/],
 ['earth',/doton|seisme|tremblement|rocher|earth/],
 ['summon',/clone|invocation|kage bunshin|summon/],
 ['time',/the world|king crimson|temps|time stop|made in heaven/],
 ['slash',/katana|sabre|epee|tranch|slash|lame|dragonslayer|samehada|soul cut/],
 ['projectile',/kunai|shuriken|projectile|pistolet|fusil|balle|fleche|arbalete|tir de/],
 ['metal',/marteau|masse|metal|armure/],
 ['spirit',/nen|reiatsu|esprit|spirit|aura spirituelle/],
 ['poison',/poison|venin|toxine/],['bleed',/saignement|hemorragie/],
 ['multi',/rafale|barrage|ora ora|muda muda|combo|multi/],
 ['blast',/explosion|rasengan|genkidama|nova|blast/]
];
export function profile(e,h={},gear=null){
 const type=e.type||'hit',op=e.tactic||'',weapon=/:g\d+:/.test(e.effect||'')||!!gear;
 const effect=(h.effects||[]).find(x=>x.key&&String(e.effect||'').endsWith(x.key));
 const label=[effect?.name,e.message,gear?.name].filter(Boolean).join(' ');
 // The actual operation is authoritative for state changes. A signature name can
 // refine damage animation, never turn a heal or status into a fictitious hit.
 let family=({ko:'ko',revive:'revive',heal:'heal',shield:'shield',cleanse:'cleanse',dodge:'dodge',skip:'control',phase:'boss',critical:'critical',counter_hit:'counter',guard:'shield',dot:'dot',buff:'buff',status:'control',ultimate:'aura',skill:'aura',skill_hit:'blast',hit:'punch'})[type]||'punch';
 if(!['ko','revive','phase','dodge','skip','critical'].includes(type)){
  if(type==='heal')family=op==='chorus'?'team':'heal';
  else if(type==='shield')family=op==='transfer'?'transfer':'shield';
  else if(type==='cleanse')family='cleanse';
  else if(OPS[op])family=OPS[op];
  else if(OPS[effect?.op])family=OPS[effect.op];
  else if(OPS[effect?.type])family=OPS[effect.type];
  if(['hit','skill_hit','skill','ultimate','counter_hit','dot'].includes(type)){
   const found=names.find(([f,r])=>r.test(norm(label)));
   if(found&& (type!=='dot'||['fire','poison','bleed'].includes(found[0])))family=found[0];
   else if(type==='hit'&&!op&&!effect){
    const who=norm(h.name+' '+h.form);
    if(/zoro|mihawk|tashigi|shanks|guts|griffith|skull knight|kenpachi|yajirobe|trunks.*epee|kakashi.*anbu|killer bee|nobunaga|sasuke.*taka/.test(who))family='slash';
    else if(/usopp|van augur|yasopp|hol horse|mista|lunch|mai.*fusil/.test(who))family='projectile';
    else if(/franky|android 16|c-16|metal cooler|cyborg/.test(who))family='metal';
    else {const target=(e.units||[]).find(x=>x.uid===e.target),strong=Number(e.damage)/(target?.maxHp||500)>.29;family=strong?'heavy':(['punch','kick','uppercut','rush','sweep'][hash(`${h.id||h.name}:${e.round||0}:${e.target||''}`)%5]);}
   }
  }
 }
 if(!PROFILES[family])family='punch';
 const [title,color,duration]=PROFILES[family];
 const rarity=['common','uncommon','rare','super_rare','epic','legendary','divine'].indexOf(h.rarity7||h.rarity);
 const seed=hash(`${h.id||h.name}:${e.effect||op||type}:${e.round||0}:${e.target||''}`);
 return {family,title,color,duration,weapon,weaponName:gear?.name||'',rank:Math.max(0,rarity),heavy:['heavy','critical','blast','execute','boss','aura'].includes(family),seed,signature:effect?.name||'',type,op};
}
export function delayFor(p,speed=1){return Math.max(130,Math.round((p.duration+90)/Math.max(1,speed)));}
