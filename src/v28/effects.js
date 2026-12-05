/** KI ARENA V28: strong reusable core mechanics + canon-informed signatures.
 * No on-play effects, hand, energy or manual selection. Exactly rarity-defined slot counts.
 */
import {heroEffects27,equipmentEffects27,V27_KEYWORDS} from '../v25/design-v27.js';
const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
const rules=[];
function add(w,n,f,definitions){rules.push({w,n:new RegExp(n,'i'),f:new RegExp(f,'i'),defs:definitions.map(d=>{const [op,name,trigger='assault',targetPolicy='default']=d.split('|');return {op,name,trigger,targetPolicy};})});}
const p=(w,n,f,...defs)=>add(w,n,f,defs);
// Signature abilities are leading slots; remaining slots are meaningful reusable mechanics.
// DRAGON BALL
p('DB','^goku$','enfant.*aventure','barrage|Nyoïbô · Rafale|assault');
p('DB','^goku$','grand singe','nova|Oozaru · Onde dévastatrice|resolve');
p('DB','^goku$','^adulte.*kaioken$','overclock|Kaioken · Dépassement|opening','sever|Kaioken · Frappe totale|assault');
p('DB','^goku$','ultra instinct.*maitrise','fate_rewrite|Ultra Instinct · Hors d’atteinte|opening','reverberation|Instinct · Contre instantané|assault');
p('DB','^goku$','ultra instinct.*sign','mirror_step|Ultra Instinct Sign · Pas insaisissable|opening');
p('DB','^goku$','blue.*kaioken','overclock|Blue Kaioken · Rupture des limites|opening');
p('DB','^goku$','super saiyan 3','overclock|SSJ3 · Puissance coûteuse|opening');
p('DB','^goku$','super saiyan 4','nova|Dragon Fist · Impact sauvage|assault');
p('DB','^goku$','super saiyan|blue|god','reverberation|Kamehameha · Décharge|assault');
p('DB','^vegeta$','ultra ego','blood_oath|Ultra Ego · Plus fort sous les coups|pressure');
p('DB','^vegeta$','blue evolution','overclock|Blue Evolution · Volonté royale|opening');
p('DB','^vegeta$','majin','nova|Explosion finale · Tout risquer|resolve');
p('DB','^vegeta$','super saiyan|blue|god','sever|Final Flash · Lumière fatale|assault');
p('DB','^freezer$','black','time_accel|Black Freezer · Écrasement éclair|opening','sever|Black Freezer · Exécution|assault');
p('DB','^freezer$','golden','nova|Golden Freezer · Déluge mortel|assault');
p('DB','^freezer$','forme finale|troisieme','sever|Death Beam · Tir fatal|assault');
p('DB','^cell$','super parfait','nova|Kamehameha solaire · Déferlante|assault');
p('DB','^cell$','imparfait|semi','devour|Cell · Absorption|assault');
p('DB','^gohan$','beast','nova|Makankôsappô Beast|assault');
p('DB','^gohan$','super saiyan 2','reverberation|Rage du Saiyan · Kamehameha|assault');
p('DB','^goku black$','rose','thread_bind|Lame Rosé · Lianes divines|assault');
p('DB','^zamasu$','immortel','fate_rewrite|Corps immortel · Dernier refus|opening');
p('DB','^vegito$|^gogeta$','blue','reverberation|Fusion · Force absolue|assault','nova|Explosion d’énergie|rhythm');
p('DB','^jiren$','pleine puissance','nova|Jiren · Explosion de puissance|assault');
p('DB','^beerus$','.*','soul_cut|Hakai · Effacement|assault');
p('DB','^buu$|^super buu$|^kid buu$','.*','devour|Majin · Absorption|assault','rescue|Régénération élastique|rhythm');
// HUNTER × HUNTER
p('HXH','^gon freecss$','transformation adulte','blood_oath|Contrat du Nen · Tout sacrifier|opening','soul_cut|Jajanken final|assault');
p('HXH','^gon freecss$','jajanken','soul_cut|Jajanken · Pierre|assault');
p('HXH','^killua zoldyck$','godspeed|kanmuru','time_accel|Kanmuru · Vitesse divine|opening','chain_jail|Éclair paralysant|assault');
p('HXH','^killua zoldyck$','assassin','mirror_step|Pas sans bruit|opening');
p('HXH','^kurapika$','emperor time','chain_jail|Chain Jail · Emprisonnement|assault','soul_swap|Emperor Time · Jugement|rhythm');
p('HXH','^kurapika$','chaines','thread_bind|Dowsing Chain · Traque|assault');
p('HXH','^hisoka morow$','post-mortem','fate_rewrite|Nen post-mortem · Rebond|opening');
p('HXH','^hisoka morow$','.*','counter_domain|Bungee Gum · Rappel|pressure');
p('HXH','^chrollo lucilfer$','.*','soul_swap|Skill Hunter · Vol de technique|assault','disperse|Bandit’s Secret · Confiscation|rhythm');
p('HXH','^meruem$','apres rose','time_accel|Meruem · Adaptation suprême|opening','nova|Photon · Foudre royale|assault');
p('HXH','^meruem$','roi','blood_oath|Roi des Chimères · Ascension|pressure');
p('HXH','^isaac netero$','.*','reverberation|Hyakushiki Kannon · 100 paumes|assault');
p('HXH','^neferpitou$','.*','overclock|Terpsichora · Marionnette|opening');
p('HXH','^komugi$','.*','astral_guard|Instinct du Gungi · Protection|opening');
p('HXH','^biscuit krueger$','.*','rescue|Cookie-chan · Restauration|rhythm');
p('HXH','^knuckle bine$','.*','chain_jail|Hakoware · Dette du Nen|assault');
p('HXH','^shoot mcmahon$','.*','thread_bind|Hotel Rafflesia · Capture|assault');
p('HXH','^machi komacine$','.*','astral_guard|Fils de Nen · Suture|rhythm');
p('HXH','^shizuku murasaki$','.*','siphon|Blinky · Aspiration|assault');
p('HXH','^feitan portor$','.*','nova|Pain Packer · Soleil levant|resolve');
p('HXH','^leorio paradinight$','.*','rescue|Soin médical · Secours|rhythm');
// NARUTO
p('NARUTO','^naruto uzumaki$','sage des six chemins','nova|Rasenshuriken Six Chemins|assault','resonance|Six Chemins · Chakra partagé|opening');
p('NARUTO','^naruto uzumaki$','mode kurama','resonance|Chakra Kurama · Volonté partagée|opening');
p('NARUTO','^naruto uzumaki$','mode ermite','reverberation|Rasen Shuriken · Impact|assault');
p('NARUTO','^naruto uzumaki$','genin|shippuden','reverberation|Kage Bunshin · Assaut coordonné|assault');
p('NARUTO','^sasuke uchiha$','rinnegan','soul_swap|Amenotejikara · Permutation|assault','nova|Indra no Ya · Foudre noire|resolve');
p('NARUTO','^sasuke uchiha$','mangekyo','chain_jail|Tsukuyomi · Regard prison|assault');
p('NARUTO','^sasuke uchiha$','genin|shippuden','chain_jail|Sharingan · Anticipation|assault');
p('NARUTO','^itachi uchiha$','mangekyo','chain_jail|Tsukuyomi · Cauchemar|assault','astral_guard|Susanoo · Miroir Yata|opening');
p('NARUTO','^itachi uchiha$','base','mirror_step|Corbeaux · Substitution|opening');
p('NARUTO','^kakashi hatake$','double mangekyo','fate_rewrite|Kamui · Intangibilité|opening');
p('NARUTO','^kakashi hatake$','mangekyo','soul_cut|Kamui · Distorsion|assault');
p('NARUTO','^madara uchiha$','jinchuriki','nova|Limbo · Impact dimensionnel|assault');
p('NARUTO','^madara uchiha$','edo tensei','astral_guard|Susanoo parfait · Défense|opening');
p('NARUTO','^obito uchiha$','kamui','mirror_step|Kamui · Intangibilité|opening');
p('NARUTO','^obito uchiha$','jinchuriki','nova|Orbes de vérité · Destruction|assault');
p('NARUTO','^kaguya otsutsuki$','.*','soul_cut|Os mortel · Annihilation|assault','gravity|Changement de dimension|rhythm');
p('NARUTO','^minato namikaze$','.*','time_accel|Hiraishin · Éclair jaune|opening');
p('NARUTO','^hashirama senju$','.*','astral_guard|Mokuton · Forêt protectrice|opening');
p('NARUTO','^sakura haruno$','ninja medecin|byakugo','rescue|Byakugō · Régénération|rhythm');
p('NARUTO','^gaara$','.*','counter_domain|Sable · Défense automatique|opening');
p('NARUTO','^nagato$','rinnegan|pain','soul_swap|Rinnegan · Voies multiples|assault');
p('NARUTO','^killer bee$','.*','overclock|Hachibi · Flux de chakra|opening');
// ONE PIECE
p('ONEPIECE','^monkey d luffy$','gear 5','nova|Bajrang Gun · Liberté de Nika|assault','mirror_step|Nika · Élastique imprévisible|opening');
p('ONEPIECE','^monkey d luffy$','gear 4.*snakeman','reverberation|Jet Culverin · Traque|assault');
p('ONEPIECE','^monkey d luffy$','gear 4','overclock|Boundman · Armement rebondissant|opening');
p('ONEPIECE','^monkey d luffy$','gear 3','shatter|Gigant Pistol · Brise-garde|assault');
p('ONEPIECE','^monkey d luffy$','gear 2','time_accel|Jet · Vitesse fulgurante|opening');
p('ONEPIECE','^monkey d luffy$','east blue','reverberation|Gum-Gum Gatling|assault');
p('ONEPIECE','^nami$','zeus','storm|Zeus · Foudre guidée|assault');
p('ONEPIECE','^nami$','post-ellipse','storm|Sorcery Clima-Tact · Orage|assault');
p('ONEPIECE','^nami$','clima-tact','thread_bind|Clima-Tact · Mirage météorologique|opening');
p('ONEPIECE','^nami$','east blue','mirror_step|Nami · Feinte du navigateur|opening');
p('ONEPIECE','^crocodile$','cross guild','venom_bloom|Sables desséchants · Tempête|rhythm');
p('ONEPIECE','^crocodile$','.*','thread_bind|Sables mouvants · Entrave|assault');
p('ONEPIECE','^trafalgar d water law$','eveil|kroom','soul_cut|KROOM · Puncture Wille|assault','soul_swap|ROOM · Téléportation|rhythm');
p('ONEPIECE','^trafalgar d water law$','.*','soul_swap|ROOM · Shambles|assault');
p('ONEPIECE','^eustass kid$','eveil|assign','magnetize|Assign · Polarité forcée|assault','nova|Damned Punk · Canon magnétique|resolve');
p('ONEPIECE','^eustass kid$','.*','magnetize|Jiki Jiki · Métal aspiré|assault');
p('ONEPIECE','^roronoa zoro$','roi des enfers|enma','soul_cut|Enma · Haki du Roi|assault');
p('ONEPIECE','^roronoa zoro$','asura','reverberation|Asura · Neuf lames|assault');
p('ONEPIECE','^roronoa zoro$','.*','reverberation|Santoryū · Triple coupe|assault');
p('ONEPIECE','^sanji$','ifrit','storm|Ifrit Jambe · Éclairs et flammes|assault');
p('ONEPIECE','^sanji$','diable jambe','burn|Diable Jambe · Brûlure|assault');
p('ONEPIECE','^sanji$','raid suit','mirror_step|Stealth Black · Disparition|opening');
p('ONEPIECE','^nico robin$','demonio fleur','thread_bind|Demonio Fleur · Immobilisation|assault');
p('ONEPIECE','^nico robin$','.*','chain_jail|Hana Hana · Clutch|assault');
p('ONEPIECE','^tony-tony chopper$','monster point','overclock|Monster Point · Explosion|opening');
p('ONEPIECE','^tony-tony chopper$','.*','rescue|Rumble Ball · Soin d’urgence|rhythm');
p('ONEPIECE','^usopp$','post-ellipse|pop green','thread_bind|Pop Green · Enracinement|assault');
p('ONEPIECE','^usopp$','.*','omen|Sniper · Calcul de trajectoire|opening');
p('ONEPIECE','^kaido$','hybride','blood_oath|Ragnaraku · Fureur draconique|pressure');
p('ONEPIECE','^kaido$','dragon azur','storm|Boro Breath · Souffle des nuages|assault');
p('ONEPIECE','^big mom$|^charlotte linlin$','.*','resonance|Homies · Appel des âmes|opening');
p('ONEPIECE','^portgas d ace$','.*','nova|Entei · Flamme impériale|assault');
p('ONEPIECE','^shanks$','.*','soul_cut|Divine Departure · Haki du Roi|assault');
p('ONEPIECE','^marshall d teach$','yami.*gura','nova|Gura Gura · Séisme noir|assault');
p('ONEPIECE','^marshall d teach$','.*','siphon|Yami Yami · Gravité sombre|assault');
p('ONEPIECE','^don quichotte doflamingo$','.*','thread_bind|Parasite · Fils invisibles|assault');
p('ONEPIECE','^boa hancock$','.*','chain_jail|Mero Mero · Pétrification|assault');
// JOJO, parts 1 to 6
p('JOJO','^jotaro kujo$','the world','time_accel|Star Platinum · Temps figé|opening','reverberation|ORA ORA · Déluge de poings|assault');
p('JOJO','^jotaro kujo$','star platinum','reverberation|Star Platinum · ORA ORA!|assault');
p('JOJO','^dio$','the world','fate_rewrite|THE WORLD · Instant suspendu|opening','reverberation|MUDA MUDA!|assault');
p('JOJO','^giorno giovanna$','gold experience requiem','fate_rewrite|GER · Retour à zéro|opening','rescue|Gold Experience · Vie rendue|rhythm');
p('JOJO','^giorno giovanna$','gold experience','astral_guard|Gold Experience · Renaissance|rhythm');
p('JOJO','^enrico pucci$','made in heaven','time_accel|Made in Heaven · Temps accéléré|opening','gravity|Effet de gravité · Accélération|rhythm');
p('JOJO','^enrico pucci$','c-moon','magnetize|C-MOON · Gravité inversée|assault');
p('JOJO','^enrico pucci$','whitesnake','chain_jail|Whitesnake · Extraction de DISQUE|assault');
p('JOJO','^jolyne cujoh$','stone free','thread_bind|Stone Free · Filets tranchants|assault');
p('JOJO','^diavolo$','king crimson','fate_rewrite|King Crimson · Temps effacé|opening','soul_cut|Epitaph · Destin écrit|assault');
p('JOJO','^yoshikage kira$','bites the dust','fate_rewrite|Bites the Dust · Retour en arrière|opening');
p('JOJO','^yoshikage kira$','killer queen','nova|Killer Queen · Explosion|assault');
p('JOJO','^josuke higashikata$','crazy diamond','astral_guard|Crazy Diamond · Réparation|rhythm');
p('JOJO','^bruno bucciarati$','sticky fingers','mirror_step|Sticky Fingers · Zip dimensionnel|opening');
p('JOJO','^guido mista$','sex pistols','reverberation|Sex Pistols · Ricochet|assault');
p('JOJO','^narancia ghirga$','aerosmith','storm|Aerosmith · Mitraillage|assault');
p('JOJO','^pannacotta fugo$','purple haze','venom_bloom|Purple Haze · Virus|rhythm');
p('JOJO','^risotto nero$','metallica','thread_bind|Metallica · Lames internes|assault');
p('JOJO','^polnareff$|^jean pierre polnareff$','silver chariot requiem','fate_rewrite|Chariot Requiem · Âmes inversées|opening');
p('JOJO','^jean pierre polnareff$','silver chariot','reverberation|Silver Chariot · Coup d’estoc|assault');
p('JOJO','^kars$','ultimate life','overclock|Kars · Organisme parfait|opening');
p('JOJO','^weather report$','heavy weather','storm|Heavy Weather · Front absolu|rhythm');
p('JOJO','^weather report$','weather report','storm|Weather Report · Orage|rhythm');
p('JOJO','^narciso anasui$','diver down','soul_cut|Diver Down · Frappe interne|assault');
p('JOJO','^hermes costello$|^ermes costello$','kiss','reverberation|Kiss · Impacts jumeaux|assault');
p('JOJO','^foo fighters$','.*','rescue|F.F. · Régénération planctonique|rhythm');
p('JOJO','^muhammad avdol$','magicians red','storm|Magician’s Red · Crossfire|assault');
p('JOJO','^kakyoin$|^noriaki kakyoin$','hierophant green','thread_bind|Emerald Splash · Filet|assault');
p('JOJO','^okuyasu nijimura$','the hand','soul_cut|The Hand · Effacement|assault');
p('JOJO','^rohan kishibe$','heavens door','chain_jail|Heaven’s Door · Ordre écrit|assault');
p('JOJO','^jonathan joestar$','hamon','reverberation|Overdrive · Hamon|assault');
p('JOJO','^joseph joestar$','hamon','reverberation|Clacker Volley · Hamon|assault');
// BERSERK
p('BERSERK','^guts$','armure guidee','blood_oath|Berserker · Rage canalisée|pressure','reverberation|Dragon Slayer · Tranche-monde|assault');
p('BERSERK','^guts$','armure du berserker','blood_oath|Armure du Berserker · Furie|pressure','nova|Dragon Slayer · Ravage|assault');
p('BERSERK','^guts$','guerrier noir','soul_cut|Dragon Slayer · Coupe profonde|assault');
p('BERSERK','^guts$','enfant|adolescent','counter_domain|Survie du mercenaire · Revers|pressure');
p('BERSERK','^griffith$','femto','fate_rewrite|Femto · Distorsion de causalité|opening','eclipse|Éclipse · Pacte démoniaque|rhythm');
p('BERSERK','^griffith$','faucon de lumiere','resonance|Faucon de lumière · Ordre céleste|opening');
p('BERSERK','^griffith$','commandant','resonance|Bande du Faucon · Charge|opening');
p('BERSERK','^skull knight$','epee des beherits','soul_cut|Épée des Beherits · Faille astrale|assault');
p('BERSERK','^skull knight$','.*','mirror_step|Chevalier au Crâne · Passage astral|opening');
p('BERSERK','^schierke$','.*','astral_guard|Schierke · Sceau astral|rhythm');
p('BERSERK','^flora$','.*','astral_guard|Flora · Barrière élémentaire|opening');
p('BERSERK','^farnese$','magie de protection','astral_guard|Farnese · Cercle protecteur|rhythm');
p('BERSERK','^casca$','bande du faucon','counter_domain|Casca · Défense de la troupe|opening');
p('BERSERK','^casca$','survivante','mirror_step|Survie de l’Éclipse · Échappée|opening');
p('BERSERK','^zodd$','apotre aile','blood_oath|Zodd · Fureur de l’apôtre|pressure');
p('BERSERK','^zodd$','humanoide','counter_domain|Zodd · Duel immortel|pressure');
p('BERSERK','^ganishka$','shiva','storm|Shiva · Tempête du monde|rhythm');
p('BERSERK','^ganishka$','forme brumeuse','mirror_step|Ganishka · Corps de brume|opening');
p('BERSERK','^grunbeld$','dragon','counter_domain|Grunbeld · Carapace de corindon|opening');
p('BERSERK','^slan$','god hand','eclipse|Slan · Séduction du Néant|rhythm');
p('BERSERK','^void$','god hand','eclipse|Void · Traité des ténèbres|rhythm');
p('BERSERK','^conrad$','.*','venom_bloom|Conrad · Peste des ombres|rhythm');
p('BERSERK','^ubik$','.*','eclipse|Ubik · Mensonges du Vide|rhythm');
p('BERSERK','^serpico$','sylphes','mirror_step|Serpico · Pas des sylphes|opening');
p('BERSERK','^isidro$','.*','reverberation|Isidro · Coup de dague|assault');
p('BERSERK','^puck$|^ivalera$','.*','rescue|Poussière d’elfe · Guérison|rhythm');
p('BERSERK','^locus$','.*','reverberation|Locus · Charge du cavalier|assault');
p('BERSERK','^irvine$','.*','omen|Irvine · Traque du chasseur|opening');

export const NEW_MECHANICS28={
 fate_rewrite:['Retour à zéro','Annule le prochain impact reçu, même de zone (2 rounds max, usage unique).','opening'],
 chain_jail:['Entrave absolue','Bloque la prochaine tactique ennemie, inflige Faiblesse et −15 % VIT pendant 1 round.','assault'],
 soul_swap:['Permutation','Vole un bonus ennemi, protège un allié et expose l’ennemi pendant 2 rounds.','assault'],
 astral_guard:['Barrière astrale','Retire les malus d’un allié et lui donne 16 % PV max de Bouclier.','rhythm'],
 devour:['Absorption','Frappe à 52 % ATQ et récupère 40 % des dégâts PV réellement infligés.','assault'],
 nova:['Déferlante','Frappe chaque ennemi vivant à 31 % ATQ ; brise 15 % de leur Bouclier.','assault'],
 overclock:['Surpassement','+22 % ATQ et +28 % VIT pendant 2 rounds ; perd 7 % de ses PV max non létal.','opening'],
 reverberation:['Assaut signature','Frappe bonus à 66 % ATQ après l’attaque normale, sans réaction en chaîne.','assault'],
 mirror_step:['Pas fantôme','Camouflage jusqu’à sa prochaine attaque ; +20 % VIT pendant 2 rounds.','opening'],
 venom_bloom:['Nuage toxique','Toxicité à tous les ennemis vivants : 2 charges de 5 % ATQ par round.','rhythm'],
 counter_domain:['Garde tactique','Bouclier 12 % PV max et riposte au prochain coup ; garde 1 round.','opening'],
 time_accel:['Accélération suprême','+30 % VIT et +12 % ATQ pendant 2 rounds ; −12 % VIT aux ennemis.','opening'],
 blood_oath:['Rage déchaînée','+30 % ATQ pendant 2 rounds, mais perd 8 % PV max non létal.','pressure'],
 soul_cut:['Tranche-âme','Frappe à 74 % ATQ et +12 % des PV actuels de la cible (plafond 100 % ATQ).','assault'],
 storm:['Tempête','Frappe tous les ennemis à 25 % ATQ et leur inflige −12 % VIT pendant 1 round.','assault'],
 magnetize:['Aimantation','Brise 20 % du Bouclier de la cible, puis applique Vulnérabilité +20 % pendant 2 rounds.','assault'],
 resonance:['Unisson','Tous les alliés vivants gagnent +12 % ATQ et +10 % VIT pendant 2 rounds.','opening'],
 eclipse:['Éclipse','Tous les ennemis subissent Faiblesse −16 % ATQ pendant 2 rounds et 1 Malédiction.','rhythm'],
 thread_bind:['Liens tranchants','La cible subit −18 % VIT et 2 Hémorragies de 8 % ATQ.','assault']
};
const baseLookup=new Map(V27_KEYWORDS.map(x=>[x.id,x]));
const hash=s=>[...String(s)].reduce((h,c)=>Math.imul(h^c.charCodeAt(0),16777619)>>>0,2166136261);
function make28(c,i,def){const {op,name,trigger,targetPolicy='default'}=def,detail=NEW_MECHANICS28[op]||[baseLookup.get(op)?.name||op,baseLookup.get(op)?.description||'Effet tactique.',trigger],strength=Math.min(1.22,1+({common:0,uncommon:.02,rare:.05,epic:.08,legendary:.12}[c.rarity]||0));
return {key:`${c.id}:v28:${i}`,type:'tactic24',op,trigger:trigger||detail[2]||'assault',name:name||detail[0],description:detail[1],strength,limit:trigger==='rhythm'?2:1,visual:({nova:'flare',storm:'orbit',fate_rewrite:'orbit',overclock:'flare',reverberation:'scatter',chain_jail:'sigil',astral_guard:'bastion',venom_bloom:'ember',soul_cut:'lance',blood_oath:'flare'}[op]||'sigil'),targetPolicy,editorial:true,origin:'V28_GAMEPLAY_CANON_INFORMED'};}
function enhanceShared28(e){if(!e||e.origin==='V28_GAMEPLAY_CANON_INFORMED')return e;
 // Common effects are deliberately reusable, with recognizable impact and real numbers.
 // Descriptions here match the v28-adjusted runtime for old tactical ops.
 const m={ward:'Bouclier de 14 % PV max.',cover:'Protège l’allié blessé : Bouclier 14 % PV max.',bastion:'Bouclier de 7 % PV max à chaque allié.',aid:'Soigne l’allié le plus blessé de 13 % PV max.',mend:'Récupère 11 % PV max.',chorus:'Soigne tous les alliés de 7 % PV max.',weaken:'Faiblesse : −18 % ATQ pendant 2 rounds.',expose:'Vulnérabilité : +18 % dégâts reçus pendant 2 rounds.',slow:'−18 % VIT pendant 2 rounds.',haste:'+18 % VIT à l’allié le plus lent pendant 2 rounds.',rally:'+14 % ATQ à l’allié le plus faible pendant 2 rounds.',inspire:'+10 % ATQ pour l’équipe pendant 2 rounds.',burn:'Brûlure : 2 impacts de 9 % ATQ.',rupture:'Brise jusqu’à 40 % ATQ du Bouclier.',echo:'Frappe un autre ennemi à 36 % ATQ.',leech:'Prochaine attaque : récupère 24 % des dégâts PV.',retaliate:'Riposte au prochain coup pour 24 % ATQ.',pierce:'Prochaine attaque : ignore 45 % du Bouclier.',drain:'Vole jusqu’à 10 % PV max de Bouclier.',transfer:'Transfère jusqu’à 12 % PV max de Bouclier.'};
 return {...e,description:m[e.op]||e.description,origin:'V28_REBALANCED_SHARED'};}
export function heroEffects28(c){const previous=heroEffects27(c),count=({common:1,uncommon:2,rare:3,epic:4,legendary:5})[c.rarity]||1;
 const name=norm(c.name),form=norm(c.form),definitions=[];
 for(const r of rules)if(r.w===c.universe&&r.n.test(name)&&r.f.test(form)){
  for(const d of r.defs)if(!definitions.some(x=>x.op===d.op))definitions.push(d);
  if(definitions.length>=Math.min(count,2))break;
 }
 const used=new Set(),out=[];
 for(const d of definitions)if(out.length<count&&!used.has(d.op)){out.push(make28(c,out.length,d));used.add(d.op);}
 // Retain useful shared effects. Do not force unique effects on every secondary character.
 for(const e of previous)if(out.length<count&&!used.has(e.op)){const x=enhanceShared28(e);out.push({...x,key:`${c.id}:v28:${out.length}`});used.add(e.op);}
 for(const op of ['ward','expose','rebuke','aid','haste','pierce','mark','mend','echo'])if(out.length<count&&!used.has(op)){out.push(make28(c,out.length,{op,trigger:baseLookup.get(op)?.trigger||'opening'}));used.add(op);}
 return out;
}
export function equipmentEffects28(g){const previous=equipmentEffects27(g),n=g.rarity==='legendary'?3:['rare','epic'].includes(g.rarity)?2:1;
 let res=previous.map(enhanceShared28);
 // Signature weapons/items are tied to their actual material, not just a hash pool.
 const s=norm(`${g.name} ${g.fruitPower||''}`);
 let op=null,name=null;
 for(const [rx,action,label] of [
 [/^moku moku no mi/,'mirror_step','Moku Moku · Écran de fumée'],
 [/^gasu gasu no mi/,'venom_bloom','Gasu Gasu · Gaz toxique'],
 [/^numa numa no mi/,'devour','Numa Numa · Marécage vorace'],
 [/^mori mori no mi/,'thread_bind','Mori Mori · Racines géantes'],
 [/^pika pika no mi/,'time_accel','Pika Pika · Lumière fulgurante'],
 [/^soru soru no mi/,'resonance','Soru Soru · Homies en éveil'],
 [/^bisu bisu no mi/,'counter_domain','Bisu Bisu · Soldats biscuits'],
 [/^doru doru no mi/,'counter_domain','Doru Doru · Mur de cire'],
 [/^hobi hobi no mi/,'chain_jail','Hobi Hobi · Corps de jouet'],
 [/^mero mero no mi/,'chain_jail','Mero Mero · Pétrification'],
 [/^ito ito no mi/,'thread_bind','Ito Ito · Fils du parasite'],
 [/^kage kage no mi/,'mirror_step','Kage Kage · Échange d’ombre'],
 [/^bari bari no mi/,'counter_domain','Bari Bari · Barrière absolue'],
 [/^zushi zushi no mi/,'storm','Zushi Zushi · Gravité'],
 [/^gura gura no mi/,'nova','Gura Gura · Séisme'],
 [/^yomi yomi no mi/,'lifebloom','Yomi Yomi · Retour à la vie'],
 [/^tori tori no mi.*phenix/,'lifebloom','Phoenix · Renaissance'],
 [/^bara bara no mi/,'mirror_step','Bara Bara · Démembrement'],
 [/^mane mane no mi/,'mirror_step','Mane Mane · Imitation'],
 [/^uo uo no mi/,'storm','Uo Uo · Souffle du dragon'],
 [/^hito hito no mi.*nika/,'reverberation','Nika · Liberté élastique'],
 [/^gomu gomu no mi/,'reverberation','Gomu Gomu · Rebond'],
 [/^woshu woshu no mi/,'disperse','Woshu Woshu · Purification'],
 [/^nagi nagi no mi/,'chain_jail','Nagi Nagi · Silence total'],
 [/^horo horo no mi/,'eclipse','Horo Horo · Dépression'],
 [/^mato mato no mi/,'omen','Mato Mato · Traque'],
 [/^kira kira no mi/,'counter_domain','Kira Kira · Défense diamant'],
 [/^doa doa no mi/,'mirror_step','Doa Doa · Porte invisible'],
 [/^fuku fuku no mi/,'counter_domain','Fuku Fuku · Habillage instantané'],
 [/^baku baku no mi/,'devour','Baku Baku · Consommation'],
 [/^tori tori no mi.*faucon/,'time_accel','Falcon · Piqué aérien'],
 [/dragon slayer/,'soul_cut','Dragon Slayer · Entaille astrale'],[/beherit/,'fate_rewrite','Beherit · Destin brisé'],[/stand arrow|fleche de stand/,'overclock','Flèche de Stand · Éveil'],[/kusanagi|enma|ame no habakiri/,'soul_cut','Lame sacrée · Tranche-âme'],[/gomu gomu|hito hito.*nika/,'reverberation','Nika · Rebonds'],[/ope ope/,'soul_swap','Ope Ope · ROOM'],[/jiki jiki/,'magnetize','Jiki Jiki · Assign'],[/doku doku/,'venom_bloom','Doku Doku · Nuage toxique'],[/goro goro/,'storm','Goro Goro · Tempête'],[/yomi yomi/,'rescue','Yomi Yomi · Retour de vie'],[/magu magu|mera mera/,'nova','Flammes · Éruption'],[/hie hie/,'chain_jail','Hie Hie · Prison de glace'],[/yami yami/,'soul_swap','Yami Yami · Gravité noire'],[/gura gura/,'nova','Gura Gura · Onde sismique'],[/bari bari/,'counter_domain','Bari Bari · Mur absolu'],[/suna suna/,'thread_bind','Suna Suna · Tempête abrasive'],[/kage kage/,'mirror_step','Kage Kage · Ombres'],[/couteaux de dio/,'reverberation','DIO · Couteaux arrêtés'],[/chaînes? du jugement|chaine du jugement/,'chain_jail','Chaînes du Jugement · Sceau'],[/senzu|haricot magique/,'rescue','Senzu · Second souffle'],
 ])if(rx.test(s)){op=action;name=label;break;}
 if(op){if(g.isDevilFruit&&!name.includes(g.name))name=g.name+' · '+name.split('·').at(-1).trim();const trigger=NEW_MECHANICS28[op]?.[2]||'assault';res=[make28(g,0,{op,name,trigger}),...res.filter(x=>x.op!==op)].slice(0,n);while(res.length<n){const alt=previous.find(x=>!res.some(r=>r.op===x.op));if(!alt)break;res.push(enhanceShared28(alt));}}
 for(const fallback of ['ward','pierce','rescue','reverberation','guardian','mark','haste','rebuke','echo','mend']){
   if(res.length>=n)break;
   if(res.some(x=>x.op===fallback))continue;
   res.push(make28(g,res.length,{op:fallback,trigger:baseLookup.get(fallback)?.trigger||'opening'}));
 }
 return res.slice(0,n).map((e,i)=>({...e,key:`${g.id}:v28:${i}`}));}
export const SIGNATURE_RULES_V28=rules.length;
export const V28_KEYWORDS=[...V27_KEYWORDS.map(x=>({...x,description:enhanceShared28({op:x.id,description:x.description}).description})),...Object.entries(NEW_MECHANICS28).map(([id,[name,description,trigger]])=>({id,name,description,trigger}))];
