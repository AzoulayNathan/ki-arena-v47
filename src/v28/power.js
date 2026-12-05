/** KI ARENA V28 - population-constrained power scaling.
 * Stats are re-ranked within each universe using canon-informed anchor constraints.
 * The 33/27/21/15/4 distribution is recomputed from TOTAL stats, not manually painted.
 * IDs never change. Non-anchor roster ranks preserve their original ordering.
 */
const clean = s => String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
const A=[];
const add=(w,n,f,p)=>A.push([w,new RegExp(n,'i'),new RegExp(f,'i'),p]);
// Dragon Ball: each major form gets a distinct rank, other characters keep their relative ordering.
for(const [n,f,p] of [
['^goku$','enfant.*aventure',.08],['^goku$','enfant.*grand singe',.20],['^goku$','adolescent',.26],['^goku$','adulte.*saiyans',.37],['^goku$','^adulte.*kaioken$',.60],['^goku$','super saiyan.*namek',.70],['^goku$','super saiyan 2',.77],['^goku$','super saiyan 3',.84],['^goku$','super saiyan 4',.90],['^goku$','super saiyan god',.91],['^goku$','super saiyan blue',.95],['^goku$','blue.*kaioken',.965],['^goku$','ultra instinct.*sign',.984],['^goku$','ultra instinct.*maitrise',.999],
['^vegeta$','saiyan.*base',.42],['^vegeta$','saiyan.*grand singe',.57],['^vegeta$','^super saiyan$',.70],['^vegeta$','super saiyan 2',.78],['^vegeta$','majin',.81],['^vegeta$','super saiyan god',.91],['^vegeta$','super saiyan blue',.948],['^vegeta$','blue evolution',.967],['^vegeta$','ultra ego',.994],
['^freezer$','premiere forme',.44],['^freezer$','deuxieme forme',.53],['^freezer$','troisieme forme',.60],['^freezer$','forme finale$',.73],['^freezer$','100 %',.77],['^freezer$','golden',.956],['^freezer$','black',.998],
['^gohan$','enfant.*saiyans',.23],['^gohan$','enfant.*namek',.35],['^gohan$','adolescent.*super saiyan$',.65],['^gohan$','adolescent.*super saiyan 2',.79],['^gohan$','potentiel ultime',.90],['^gohan$','beast',.988],
['^cell$','imparfait',.48],['^cell$','semi-parfait',.61],['^cell$','^parfait$',.78],['^cell$','super parfait',.83],
['^beerus$','.*',.982],['^jiren$','puissance contenue',.86],['^jiren$','pleine puissance',.987],['^gogeta$','blue',.993],['^vegito$','blue',.992],['^goku black$','^base$',.75],['^goku black$','rose',.938],
])add('DB',n,f,p);
// HXH: royal guard < Meruem, Netero < post-Rose; two-stage Gon / Killua progressions.
for(const [n,f,p] of [
['^gon freecss$','examen hunter',.19],['^gon freecss$','jajanken',.56],['^gon freecss$','transformation adulte',.993],
['^killua zoldyck$','assassin',.48],['^killua zoldyck$','godspeed|kanmuru',.86],
['^kurapika$','chaines du jugement',.61],['^kurapika$','emperor time',.87],
['^meruem$','roi des fourmis',.978],['^meruem$','apres rose',.999],
['^isaac netero$','.*',.967],['^neferpitou$','.*',.947],['^chrollo lucilfer$','.*',.921],
['^hisoka morow$','^base$',.875],['^hisoka morow$','post-mortem',.922],
['^komugi$','.*',.06],['^leorio paradinight$','.*',.28],
])add('HXH',n,f,p);
// Naruto: no deity weaker than human-era character; advanced modes > base forms.
for(const [n,f,p] of [
['^naruto uzumaki$','genin',.19],['^naruto uzumaki$','shippuden.*base',.41],['^naruto uzumaki$','chakra kyubi',.59],['^naruto uzumaki$','mode ermite',.78],['^naruto uzumaki$','mode chakra de kurama',.87],['^naruto uzumaki$','mode kurama maitrise',.93],['^naruto uzumaki$','sage des six chemins',.995],
['^sasuke uchiha$','genin',.19],['^sasuke uchiha$','marque maudite ii',.47],['^sasuke uchiha$','shippuden.*base',.59],['^sasuke uchiha$','mangekyo sharingan',.82],['^sasuke uchiha$','mangekyo eternel',.91],['^sasuke uchiha$','rinnegan',.991],
['^itachi uchiha$','^base$',.82],['^itachi uchiha$','mangekyo',.882],['^minato namikaze$','^base$',.84],['^minato namikaze$','edo tensei',.91],
['^kakashi hatake$','jonin',.58],['^kakashi hatake$','mangekyo sharingan',.81],['^kakashi hatake$','double mangekyo',.953],
['^madara uchiha$','vivant',.87],['^madara uchiha$','edo tensei',.93],['^madara uchiha$','jinchuriki',.992],['^obito uchiha$','masque',.79],['^obito uchiha$','rinnegan',.86],['^obito uchiha$','jinchuriki',.984],
['^hashirama senju$','.*',.944],['^kaguya otsutsuki$','.*',.999],
['^gaara$','examen',.40],['^gaara$','shukaku',.58],['^gaara$','kazekage',.76],['^sakura haruno$','genin',.15],['^sakura haruno$','ninja medecin',.52],['^sakura haruno$','byakugo',.76],
])add('NARUTO',n,f,p);
// One Piece: two explicitly identified base/awakened inversions are fixed.
for(const [n,f,p] of [
['^monkey d luffy$','east blue',.18],['^monkey d luffy$','gear 2$',.44],['^monkey d luffy$','gear 3$',.53],['^monkey d luffy$','gear 4.*boundman',.84],['^monkey d luffy$','gear 4.*snakeman',.89],['^monkey d luffy$','gear 5|nika',.998],
['^trafalgar d water law$','^base$',.79],['^trafalgar d water law$','eveil|kroom',.91],
['^eustass kid$','^base$',.77],['^eustass kid$','eveil|assign',.89],
['^nami$','east blue',.10],['^nami$','clima tact.*alabasta',.24],['^nami$','post ellipse',.42],['^nami$','zeus',.63],
['^crocodile$','alabasta',.62],['^crocodile$','marineford',.72],['^crocodile$','cross guild',.86],
['^roronoa zoro$','chasseur',.31],['^roronoa zoro$','asura',.72],['^roronoa zoro$','roi des enfers',.87],['^roronoa zoro$','enma',.93],
['^sanji$','baratie',.26],['^sanji$','diable jambe',.64],['^sanji$','raid suit',.83],['^sanji$','ifrit',.914],
['^tony-tony chopper$','brain point',.11],['^tony-tony chopper$','monster point',.65],
['^nico robin$','baroque works',.22],['^nico robin$','demonio fleur',.83],
['^kaido$','forme humaine',.94],['^kaido$','dragon azur',.97],['^kaido$','hybride',.986],
['^marshall d teach$','yami yami$',.86],['^marshall d teach$','yami.*gura',.963],
['^portgas d ace$','.*',.843],['^shanks$','.*',.994],
])add('ONEPIECE',n,f,p);
for(const [n,f,p] of [
['^enrico pucci$','whitesnake',.72],['^enrico pucci$','c moon',.89],['^enrico pucci$','made in heaven',.998],
['^giorno giovanna$','gold experience$',.81],['^giorno giovanna$','gold experience requiem',.999],
['^jotaro kujo$','partie 3',.88],['^jotaro kujo$','partie 4',.86],['^jotaro kujo$','partie 6',.84],['^jotaro kujo$','the world',.951],
['^dio$','the world',.962],['^dio brando$','vampire',.83],
['^jolyne cujoh$','stone free',.86],['^diavolo$','king crimson',.972],
['^kars$','pillar man',.79],['^kars$','ultimate life',.967],
['^weather report$','weather report$',.82],['^weather report$','heavy weather',.954],
['^yoshikage kira$','killer queen$',.89],['^yoshikage kira$','bites the dust',.954],
])add('JOJO',n,f,p);
for(const [n,f,p] of [
['^guts$','enfant',.05],['^guts$','adolescent',.20],['^guts$','capitaine',.61],['^guts$','guerrier noir',.81],['^guts$','armure du berserker',.92],['^guts$','armure guidee',.974],
['^griffith$','captif',.02],['^griffith$','commandant',.65],['^griffith$','faucon de lumiere',.994],['^griffith$','femto',.998],
['^casca$','bande du faucon',.44],['^casca$','survivante',.11],['^casca$','memoire restauree',.57],
['^zodd$','apparence humanoide',.75],['^zodd$','apotre aile',.91],
['^ganishka$','empereur',.45],['^ganishka$','forme brumeuse',.87],['^ganishka$','shiva',.978],
['^grunbeld$','chevalier',.75],['^grunbeld$','dragon',.919],
['^skull knight$','chevalier errant',.93],['^skull knight$','epee des beherits',.981],
['^void$','god hand',.999],['^slan$','god hand',.987],
])add('BERSERK',n,f,p);

const rarity=['common','uncommon','rare','epic','legendary'];
function quotas(n){const exact=[.33,.27,.21,.15,.04].map(x=>x*n),q=exact.map(Math.floor),m=n-q.reduce((a,b)=>a+b,0);const ix=[0,1,2,3,4].sort((a,b)=>(exact[b]-q[b])-(exact[a]-q[a])||a-b);for(let i=0;i<m;i++)q[ix[i]]++;return q;}
export function rebalanceHeroes28(all){const out=[];
 for(const world of [...new Set(all.map(c=>c.universe))]){
  const cards=all.filter(c=>c.universe===world),ordered=[...cards].sort((a,b)=>a.total-b.total||a.id.localeCompare(b.id));
  const base=new Map(ordered.map((c,i)=>[c.id, i/Math.max(1,ordered.length-1)]));
  const weighted=cards.map(c=>{const n=clean(c.name),f=clean(c.form);let p=base.get(c.id),anchor=null;
   for(const [w,nr,fr,val] of A)if(w===world&&nr.test(n)&&fr.test(f)){p=val;anchor=val;break;}
   return {c,p,anchor};
  }).sort((a,b)=>a.p-b.p||a.c.id.localeCompare(b.c.id));
  const q=quotas(weighted.length);let cuts=q.map((_,i)=>q.slice(0,i+1).reduce((a,b)=>a+b,0));
  weighted.forEach(({c,anchor},i)=>{
   const position=i/Math.max(1,weighted.length-1);const total=Math.round(285+1465*Math.pow(position,1.22));
   // Ratios preserve each fighter's specialty (speed/tank/damage) while normalizing universes.
   const rA=c.attack/Math.max(1,c.total),rS=c.speed/Math.max(1,c.total);
   const atk=Math.max(1,Math.round(total*rA)),speed=Math.max(1,Math.round(total*rS)),hp=Math.max(1,total-atk-speed);
   const ri=cuts.findIndex(v=>i<v),tier=rarity[Math.max(0,ri)];
   out.push({...c,attack:atk,maxHp:hp,speed,total:atk+hp+speed,rarity:tier,rank:i+1,percentile:position,powerRank28:i+1,powerAnchor28:anchor,statsOrigin28:'SCORE_POOL_NORMALIZED'});
  });
 }
 return out;
}
export const ANCHORS_V28=A.length;
