/** KI ARENA V27. Design layer for automatic rounds; no hand, energy or manual actions.
 * Mechanic IDs are executed by the battle tactic runtime, not display-only labels.
 */
import {TACTIC_PROFILES} from '../v24/tactics.js';
const COUNT={common:1,uncommon:2,rare:3,epic:4,legendary:5};
const hash=s=>[...String(s)].reduce((n,c)=>Math.imul(n^c.charCodeAt(0),16777619)>>>0,2166136261);
const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const uid=(c,i)=>`${c.id}:v27:${i}`;
// First mechanic is a signature; further techniques follow that fighter's style and progression.
const MECH={
 poison:['Toxicité','Empoisonne : 3 charges, dégâts au début de chaque round.'],
 bleed:['Hémorragie','2 rounds : chaque action fait saigner la cible.'],
 shatter:['Fracture','Brise le Bouclier et expose la cible pendant 2 rounds.'],
 veil:['Camouflage','Se rend inciblable jusqu’à sa prochaine attaque ou la fin du round.'],
 barrage:['Rafale','Enchaîne 2 impacts bonus de 30 % ATQ, sans nouvelle réaction.'],
 stasis:['Temps figé','Interrompt la prochaine attaque ; la cible résiste ensuite au contrôle.'],
 torment:['Malédiction','Maudit la cible : dégâts après chacune de ses attaques pendant 2 rounds.'],
 fury:['Furie','+18 % ATQ pendant 2 rounds ; subit 5 % PV max.'],
 sever:['Exécution','Impact de 65 % ATQ ; doublé sur cible sous 30 % PV.'],
 rescue:['Sauvetage','Soigne l’allié le plus blessé et lui donne un Bouclier.'],
 siphon:['Absorption','Draine 35 % ATQ et récupère la moitié des dégâts réels.'],
 disperse:['Dispersion','Purge un bonus défensif ennemi et le rend Vulnérable.'],
 rallying:['Ralliement','Chaque allié gagne +9 % ATQ pendant 2 rounds.'],
 ricochet:['Ricochet','Frappe 2 autres ennemis à 25 % ATQ, sans récursion.'],
 guardian:['Rempart','Gagne un Bouclier et attire les attaques pendant 1 round.'],
 lifebloom:['Renaissance','Réanime un allié KO à 25 % PV ; 1 fois par équipe et par combat.'],
 gravity:['Gravité','Ralentit tous les ennemis pendant 2 rounds.'],
 omen:['Présage','Marque l’ennemi le plus fragile et baisse sa vitesse.'],
 rebuke:['Contre-mesure','Bouclier 6 % PV et riposte au prochain coup reçu.'],
 contagion:['Contagion','Diffuse 2 charges de Toxicité sur les ennemis encore sains.'],
 ward:['Bouclier','Gagne un Bouclier égal à 7 % de ses PV max.'],
 cover:['Protection','Bouclier de 7 % PV max sur l’allié le plus blessé.'],
 bastion:['Formation','Tous les alliés gagnent 3 % PV max de Bouclier.'],
 mend:['Second souffle','Récupère 6 % de ses PV max.'],
 aid:['Soutien','Soigne l’allié le plus blessé de 7 % PV max.'],
 chorus:['Harmonie','Soigne tous les alliés de 3 % PV max.'],
 purify:['Purification','Dissipe les malus de l’allié le plus affecté.'],
 rupture:['Brise-garde','Détruit jusqu’à 25 % ATQ de Bouclier.'],
 burn:['Brûlure','Inflige 2 ticks de brûlure à 6 % ATQ.'],
 expose:['Vulnérabilité','La cible reçoit +8 % dégâts pendant 2 rounds.'],
 weaken:['Faiblesse','-8 % ATQ à la cible pendant 2 rounds.'],
 slow:['Entrave','-12 % VIT à la cible pendant 2 rounds.'],
 rally:['Assistance','+8 % ATQ à l’allié le plus faible pendant 2 rounds.'],
 haste:['Accélération','+12 % VIT à l’allié le plus lent pendant 2 rounds.'],
 provoke:['Provocation','Attire les attaques normales pendant 2 rounds.'],
 mark:['Traque','La prochaine attaque vise l’ennemi le plus blessé.'],
 retaliate:['Riposte','Renvoie 12 % ATQ au prochain coup subi.'],
 leech:['Vol de vie','La prochaine attaque soigne de 12 % des dégâts réels.'],
 pierce:['Perce-garde','La prochaine attaque ignore 30 % Bouclier.'],
 silence:['Silence','Bloque la prochaine tactique ennemie pendant 1 round.'],
 echo:['Impact bonus','Frappe un second ennemi à 18 % ATQ.'],
 transfer:['Relais','Transfère jusqu’à 7 % PV max de Bouclier vers un allié.'],
 drain:['Drain de Bouclier','Vole jusqu’à 6 % PV max de Bouclier à la cible.'],
 inspire:['Élan collectif','Tous les alliés gagnent +4 % ATQ pendant 2 rounds.'],
};
const OFFENSE=['barrage','shatter','pierce','sever','expose','echo','mark','retaliate','rupture','drain','leech'];
const DEFENSE=['guardian','ward','cover','bastion','rebuke','retaliate','mend','provoke','transfer'];
const UTILITY=['omen','mark','silence','slow','gravity','purify','haste','rallying','rally','inspire'];
const HEALER=['aid','rescue','chorus','lifebloom','cover','purify','mend','transfer','rally'];
const VOLATILE=['fury','barrage','burn','shatter','sever','retaliate','leech','rupture'];
const TOXIC=['poison','contagion','bleed','torment','slow','disperse'];
const GRAVITY=['gravity','stasis','omen','slow','mark','shatter'];
const STEALTH=['veil','omen','rebuke','mark','pierce','sever'];
function style(c){const s=norm(`${c.name} ${c.form}`);const w=c.universe;
 const signatures=[];
 const add=(rx,op,title,trigger)=>{if(rx.test(s))signatures.push([op,title,trigger]);};
 if(w==='JOJO'){
  add(/made.in.heaven/,'gravity','Made in Heaven · Accélération du destin','opening');
  add(/c.moon/,'gravity','C-MOON · Gravité inversée','assault');
  add(/whitesnake/,'silence','Whitesnake · Extraction de DISQUE','assault');
  add(/gold.experience.requiem/,'rebuke','Retour à zéro','pressure');
  add(/gold.experience/,'rescue','Gold Experience · Source de vie','rhythm');
  add(/star.platinum.*world|the.world.*temps.arrete|dio.*the.world/,'stasis','THE WORLD · Temps arrêté','assault');
  add(/star.platinum/,'barrage','ORA ORA !','assault');
  add(/stone.free/,'bleed','Stone Free · Fils tranchants','assault');
  add(/kiss|ermes/,'barrage','Kiss · Double impact','assault');
  add(/foo.fighters|f\.f\./,'mend','F.F. · Colonies régénérantes','rhythm');
  add(/weather.report|heavy.weather/,'gravity','Weather Report · Front climatique','rhythm');
  add(/diver.down/,'pierce','Diver Down · Assaut interne','assault');
  add(/crazy.diamond/,'rescue','Crazy Diamond · Réparation','rhythm');
  add(/killer.queen|bites.the.dust/,'shatter','Killer Queen · Bombe primaire','assault');
  add(/king.crimson/,'veil','King Crimson · Temps effacé','pressure');
  add(/purple.haze/,'poison','Purple Haze · Virus mortel','assault');
  add(/heaven.s.door/,'silence','Heaven’s Door · Page blanche','assault');
  add(/sticky.fingers/,'veil','Sticky Fingers · Zip d’évasion','pressure');
  add(/silver.chariot/,'barrage','Silver Chariot · Estocade','assault');
  add(/the.hand/,'sever','The Hand · Effacement','assault');
  add(/metallica/,'bleed','Metallica · Lames internes','assault');
  add(/green.day/,'poison','Green Day · Moisissure','rhythm');
  add(/white.album/,'guardian','White Album · Armure de glace','opening');
  add(/hamon|onde/,'pierce','Hamon · Onde conductrice','assault');
  add(/ultimate.life.form|kars.*ultime/,'fury','Kars · Adaptation parfaite','resolve');
 }
 if(w==='BERSERK'){
  add(/guts.*berserker/,'fury','Armure du Berserker · Rage aveugle','resolve');
  add(/guts.*dragon.slayer|guts.*guerrier.noir/,'shatter','Dragon Slayer · Fente abyssale','assault');
  add(/guts.*enfant|guts.*adolescent/,'rebuke','Volonté de survie','pressure');
  add(/griffith.*femto/,'torment','Éclipse · Pacte maudit','rhythm');
  add(/griffith.*faucon|griffith.*lumiere/,'rallying','Faucon de lumière · Ordre absolu','opening');
  add(/skull.knight|chevalier.au.crane/,'sever','Épée de causauté · Entaille','assault');
  add(/schierke|flora|danann|molda/,'rescue','Magie astrale · Protection','rhythm');
  add(/zodd.*apotre|zodd.*aile/,'fury','Zodd · Métamorphose du carnage','resolve');
  add(/zodd/,'retaliate','Zodd · Duel éternel','pressure');
  add(/ganishka.*shiva/,'gravity','Shiva · Tempête primordiale','rhythm');
  add(/ganishka/,'gravity','Ganishka · Corps de brume','opening');
  add(/grunbeld.*dragon/,'guardian','Corindon · Carapace draconique','opening');
  add(/grunbeld/,'shatter','Grunbeld · Marteau colossal','assault');
  add(/casca|farnese/,'guardian','Serment de protection','opening');
  add(/serpico/,'veil','Serpico · Pas de vent','opening');
  add(/irvine/,'omen','Irvine · Trait de chasse','assault');
  add(/locus/,'pierce','Locus · Charge de la Lune','assault');
  add(/rakshas/,'veil','Rakshas · Voile d’ombre','opening');
  add(/slan/,'torment','Slan · Tentation du Néant','rhythm');
  add(/void/,'stasis','Void · Causalité scellée','assault');
  add(/conrad/,'poison','Conrad · Épidémie','rhythm');
  add(/ubik/,'torment','Ubik · Mensonge','rhythm');
  add(/mozgus/,'guardian','Dogme de fer','opening');
  add(/puck|pack|peck|ivalera/,'aid','Poussière d’elfe · Soin','rhythm');
  add(/isidro/,'barrage','Dagues jumelles','assault');
 }
 if(w==='DB'){
  add(/goku.*enfant.*grand.singe/,'fury','Oozaru · Rage primitive','resolve');
  add(/goku.*enfant/,'barrage','Nyoïbô · Enchaînement','assault');
  add(/goku.*kaioken/,'fury','Kaioken · Surcharge','resolve');
  add(/goku.*ultra.instinct/,'veil','Ultra Instinct · Esquive absolue','pressure');
  add(/goku.*super.saiyan|goku.*blue|goku.*ssj/,'barrage','Kamehameha · Déferlante','assault');
  add(/goku.black.*rose/,'pierce','Rosé · Lame divine','assault');
  add(/vegeta.*final.flash|vegeta.*super.saiyan/,'sever','Final Flash · Percussion','assault');
  add(/freezer|frieza/,'torment','Rayon de la mort','assault');
  add(/cell/,'siphon','Absorption biologique','assault');
  add(/buu/,'mend','Régénération Majin','rhythm');
 }
 if(w==='ONEPIECE'){
  add(/luffy.*gear.5|luffy.*nika/,'barrage','Nika · Liberté totale','assault');
  add(/luffy.*gear.4/,'barrage','Gomu Gomu no Kong Gun','assault');
  add(/luffy.*gear.2/,'fury','Gear Second · Jet','opening');
  add(/luffy.*gear.3/,'shatter','Gear Third · Gigant','assault');
  add(/nami.*zeus/,'ricochet','Zeus · Thunderbolt Tempo','assault');
  add(/nami.*clima|nami.*ellipse/,'omen','Clima-Tact · Mirages','opening');
  add(/nami/,'veil','Nami · Esquive du navigateur','opening');
  add(/crocodile/,'bleed','Sables desséchants','assault');
  add(/law|trafalgar/,'disperse','ROOM · Shambles','assault');
  add(/kid|eustass/,'shatter','Assign · Force magnétique','assault');
  add(/zoro/,'barrage','Santoryu · Lames croisées','assault');
  add(/sanji/,'burn','Diable Jambe · Brasier','assault');
  add(/chopper/,'rescue','Rumble Ball · Secours','rhythm');
  add(/robin/,'guardian','Hana Hana · Étreinte','opening');
  add(/kaido/,'fury','Kaido · Foudre divine','resolve');
  add(/big.mom|linlin/,'rallying','Soru Soru · Ordre des homies','rhythm');
  add(/ace/,'burn','Mera Mera · Hiken','assault');
 }
 if(w==='HXH'){
  add(/gon.*adulte/,'fury','Contrat du Nen · Tout sacrifier','resolve');
  add(/gon/,'sever','Jajanken · Pierre','assault');
  add(/killua.*godspeed|killua.*kanmuru/,'stasis','Godspeed · Électro-stase','assault');
  add(/killua/,'haste','Pas de l’assassin','opening');
  add(/kurapika.*empereur|kurapika.*chain/,'silence','Chain Jail · Prison','assault');
  add(/hisoka/,'rebuke','Bungee Gum · Renvoi','pressure');
  add(/chrollo/,'disperse','Skill Hunter · Vol de technique','assault');
  add(/meruem/,'fury','Roi des Chimères · Évolution','resolve');
  add(/netero/,'barrage','Hyakushiki Kannon · 100 frappes','assault');
  add(/biscuit/,'rescue','Massage · Restauration','rhythm');
 }
 // Derive a coherent profile for lesser-known named characters rather than random tactics.
 let archetype='versatile';
 if(/poison|venin|virus|mold|fong|spore|sang.brulant|acid|tox|snake|serpent|doku/.test(s))archetype='toxic';
 else if(/soin|heal|medec|elfe|fairy|priest|pretre|sage|guide|apprenti|soeur|miko|herbor|alchim|shizune/.test(s))archetype='healer';
 else if(/ombre|ninja|assassin|invis|furtif|shadow|infiltr|black.sabbath|cream|voleur/.test(s))archetype='stealth';
 else if(/gravit|c.moon|astral|sorc|magie|time|temps|fate|destin|dimens|cosmi/.test(s))archetype='gravity';
 else if(/rage|berserk|dragon|demon|apotre|ozaru|monstre|monster|giant|colossal|god|femto/.test(s))archetype='volatile';
 else if(/bouclier|armure|garde|guardian|protect|defens|soldat|samourai|knight|chival|tank/.test(s))archetype='defensive';
 else if(/lame|epee|sabre|fencing|shuriken|kunai|fusil|tireur|archer|sniper|sword|blade|katana|swordman/.test(s))archetype='offensive';
 else if(/strateg|plan|chef|intellect|polit|command|tact|detect|inform|telepat|calcul|espion/.test(s))archetype='utility';
 const pool={offensive:OFFENSE,defensive:DEFENSE,utility:UTILITY,healer:HEALER,volatile:VOLATILE,toxic:TOXIC,gravity:GRAVITY,stealth:STEALTH,versatile:['mark','ward','haste','expose','retaliate','aid','pierce','silence']}[archetype];
 return {signatures,archetype,pool};
}
const TRIGGER={poison:'assault',bleed:'assault',shatter:'assault',veil:'opening',barrage:'assault',stasis:'assault',torment:'assault',fury:'resolve',sever:'assault',rescue:'rhythm',siphon:'assault',disperse:'assault',rallying:'opening',ricochet:'assault',guardian:'opening',lifebloom:'resolve',gravity:'rhythm',omen:'opening',rebuke:'pressure',contagion:'rhythm',ward:'opening',cover:'opening',bastion:'rhythm',mend:'rhythm',aid:'rhythm',chorus:'rhythm',purify:'rhythm',rupture:'assault',burn:'assault',expose:'assault',weaken:'assault',slow:'opening',rally:'rhythm',haste:'opening',provoke:'opening',mark:'assault',retaliate:'pressure',leech:'assault',pierce:'assault',silence:'assault',echo:'assault',transfer:'pressure',drain:'assault',inspire:'opening'};
// Each trigger variant changes how the same keyword plays (opening, counter, tempo, comeback).
const TRIGGER_VARIANTS={
 poison:['opening','assault','resolve'],bleed:['assault','pressure','resolve'],shatter:['opening','assault','resolve'],
 veil:['opening','pressure','resolve'],barrage:['assault','pressure','resolve'],stasis:['opening','assault','resolve'],
 torment:['opening','assault','rhythm'],fury:['opening','rhythm','resolve'],sever:['assault','pressure','resolve'],
 rescue:['opening','rhythm','pressure'],siphon:['assault','pressure','resolve'],disperse:['opening','assault','rhythm'],
 rallying:['opening','rhythm','resolve'],ricochet:['assault','pressure','resolve'],guardian:['opening','rhythm','pressure'],
 lifebloom:['resolve','rhythm','pressure'],gravity:['opening','rhythm','assault'],omen:['opening','rhythm','assault'],
 rebuke:['opening','pressure','resolve'],contagion:['opening','assault','rhythm'],
 ward:['opening','rhythm','pressure'],cover:['opening','rhythm','pressure'],bastion:['opening','rhythm','pressure'],
 mend:['opening','rhythm','pressure'],aid:['opening','rhythm','pressure'],chorus:['opening','rhythm','pressure'],
 purify:['opening','rhythm','pressure'],rupture:['assault','pressure','resolve'],burn:['assault','rhythm','resolve'],
 expose:['opening','assault','resolve'],weaken:['opening','assault','pressure'],slow:['opening','rhythm','assault'],
 rally:['opening','rhythm','resolve'],haste:['opening','rhythm','resolve'],provoke:['opening','rhythm','pressure'],
 mark:['opening','assault','resolve'],retaliate:['opening','pressure','resolve'],leech:['assault','pressure','resolve'],
 pierce:['opening','assault','resolve'],silence:['opening','assault','rhythm'],echo:['assault','pressure','resolve'],
 transfer:['opening','pressure','rhythm'],drain:['assault','pressure','resolve'],inspire:['opening','rhythm','resolve']
};
function trigger27(c,i,op){const base=TRIGGER[op]||'opening';if(c.rarity==='common'||c.rarity==='uncommon')return base;
 const list=TRIGGER_VARIANTS[op]||[base];return list[hash(c.id+'|'+op+'|'+i)%list.length];}
const VISUAL={poison:'ember',bleed:'fracture',shatter:'fracture',veil:'vortex',barrage:'scatter',stasis:'orbit',torment:'sigil',fury:'flare',sever:'lance',rescue:'aid',siphon:'siphon',disperse:'purify',rallying:'banner',ricochet:'ricochet',guardian:'bastion',lifebloom:'restore',gravity:'orbit',omen:'reticle',rebuke:'ricochet',contagion:'ember'};
function description27(op,m){const pct=n=>Math.round(n*m);const exact={
 poison:`3 charges de Toxicité · ${pct(3.5)} % ATQ par charge au début du round.`,
 bleed:`Hémorragie 2 rounds · ${pct(8.5)} % ATQ après chaque action ennemie.`,
 shatter:`Brise jusqu’à ${pct(48)} % ATQ de Bouclier ; applique Vulnérabilité 2 rounds.`,
 barrage:`2 frappes bonus de ${pct(31)} % ATQ chacune, sans réaction en chaîne.`,
 torment:`Malédiction 2 rounds · ${pct(7)} % ATQ après chaque action ennemie.`,
 fury:`+${pct(18)} % ATQ pendant 2 rounds ; perd ${pct(5)} % PV max (non létal).`,
 sever:`Impact de ${pct(65)} % ATQ ; doublé si cible sous 30 % PV.`,
 rescue:`Soigne ${pct(11)} % PV max et accorde ${pct(8)} % de Bouclier à l’allié blessé.`,
 siphon:`Frappe à ${pct(35)} % ATQ ; récupère 50 % des dégâts PV infligés.`,
 disperse:`Retire les bonus défensifs et applique ${pct(8)} % Vulnérabilité 2 rounds.`,
 rallying:`+${pct(9)} % ATQ à toute l’équipe pendant 2 rounds.`,
 ricochet:`Frappe 2 autres ennemis à ${pct(25)} % ATQ, sans récursion.`,
 guardian:`Gagne ${pct(13)} % PV max de Bouclier et Provocation 1 round.`,
 lifebloom:`Relève 1 allié KO à ${pct(25)} % PV · 1 fois par équipe/combat.`,
 gravity:`-${pct(16)} % VIT à tous les ennemis pendant 2 rounds.`,
 omen:`Marque une cible et lui retire ${pct(12)} % VIT pendant 2 rounds.`,
 rebuke:`Gagne ${pct(6)} % PV max de Bouclier et riposte au prochain coup.`,
 contagion:`2 charges de Toxicité à chaque ennemi sain · ${pct(2.5)} % ATQ par charge.`,
 };if(exact[op])return exact[op];const v=MECH[op]?.[1]||'';return v.replace(/(\d+(?:[,.]\d+)?) ?%/g,(_,n)=>`${Math.round(Number(n.replace(',','.'))*m)} %`);}
function make(c,i,op,name=null,trigger=null){const m=MECH[op]||MECH.ward,t=trigger||trigger27(c,i,op),strength=Math.min(1.25,({common:1,uncommon:1.04,rare:1.08,epic:1.14,legendary:1.22}[c.rarity]||1)+(hash(c.id+op)%2)*.02);return {key:uid(c,i),type:'tactic24',op,trigger:t,strength,limit:t==='rhythm'?2:1,visual:VISUAL[op]||TACTIC_PROFILES.find(x=>x.op===op)?.visual||'sigil',name:name||m[0],description:description27(op,strength),origin:'V27_GAMEPLAY_ADAPTATION',editorial:true,targetPolicy:'default'};}
export function heroEffects27(c){if(c.catalogVersion!==25)return c.effects||[];
 const n=COUNT[c.rarity]||1,{signatures,pool}=style(c);const res=[],used=new Set();
 for(const [op,name,t] of signatures){if(res.length>=n)break;if(used.has(op))continue;res.push(make(c,res.length,op,name,t));used.add(op);}
 const seed=hash(c.person||c.id);
 for(let i=0;res.length<n&&i<70;i++){
  const op=pool[(seed%pool.length+i*3)%pool.length];
  if(used.has(op))continue;
  res.push(make(c,res.length,op));used.add(op);
 }
 // Last fallback: exactly the number of slots dictated by rarity.
 for(const op of ['ward','mark','haste','rebuke','cover'])if(res.length<n&&!used.has(op)){res.push(make(c,res.length,op));used.add(op);}
 return res;
}
function fruitEffect(g){if(g.fruitGameplayOp)return g.fruitGameplayOp;const s=norm(g.name+' '+(g.fruitPower||''));
 const groups=[[/doku|poison|venin|gaz|moku|gasu|mushi|bara.*tox/, 'poison'],[/mera|magu|netsu|atsu|yaki|hono|flamme|feu|foudre|goro/,'burn'],[/hie|yuki|kori|cold|glace/,'stasis'],[/pika|soru|speed|sube/,'veil'],[/yami|nagi|silenc|horo/,'silence'],[/gura|bomu|kilo|ton|zushi|grav|iwa/,'shatter'],[/ope|room|hobi|memo|mane/,'disperse'],[/yomi|tori|phoenix/,'lifebloom'],[/bari|kira|supa|castle/,'guardian'],[/ito|hana|mochi|gomu|nika|bane|pamu/,'barrage'],[/suna|mori|sabi|noro/,'slow'],[/hito|mogu|zoan|tori|inu|neko|uma|ryu|ushi|kame|hebi|ou/,'fury']];
 return groups.find(([re])=>re.test(s))?.[1]||(['sever','omen','ward','veil','siphon'][hash(g.id)%5]);
}
function kind(g){if(g.fruitPower||g.isDevilFruit)return 'fruit';if(g.category==='arme')return 'arme';return g.category||'outil';}
export function equipmentEffects27(g){const n=g.rarity==='legendary'?3:['rare','epic'].includes(g.rarity)?2:1;
 const s=norm(g.name),kindName=kind(g);
 const pools={fruit:['fury','sever','poison','veil','shatter','stasis','siphon'],arme:['pierce','shatter','barrage','bleed','sever','mark','retaliate'],armure:['guardian','ward','cover','rebuke','bastion','mend','purify'],outil:['omen','mark','haste','silence','rescue','disperse','slow'],consommable:['aid','rescue','ward','purify','rallying','mend','haste']};
 const pool=pools[kindName]||pools.outil;
 let first=kindName==='fruit'?fruitEffect(g):/dragon.slayer|griffe|epee|sabre|lame|katana|kiba|kitetsu|enma/.test(s)?'shatter':/bandage|senzu|medicine|trousse|baume|soin|herbe/.test(s)?'rescue':/armure|bouclier|cape|plastron/.test(s)?'guardian':/poison|venin|virus/.test(s)?'poison':/bague|collier|lunette|scouter/.test(s)?'omen':pool[hash(g.name)%pool.length];
 const picked=[first],seed=hash(g.id);for(let i=0;picked.length<n&&i<60;i++){const op=pool[(seed+i*2)%pool.length];if(!picked.includes(op))picked.push(op);}
 const res=picked.map((op,i)=>make(g,i,op,i===0?`${g.name} · ${MECH[op][0]}`:null));
 if(g.heal&&res.length){res[0]=make(g,0,'rescue',`${g.name} · Soin de préparation`,'opening');}
 return res;
}
export const V27_KEYWORDS=Object.entries(MECH).map(([id,[name,description]])=>({id,name,description,trigger:TRIGGER[id]||'opening'}));
