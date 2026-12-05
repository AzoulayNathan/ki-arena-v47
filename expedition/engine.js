import {sevenCatalog,RARITIES,RARITY_MAP,fnv,WORLDS} from './catalog.js';
const C=sevenCatalog();
export const SAVE_KEY='kiarena:expedition:v35:save';
export const VERSION=35;
export const MAP_W=36, MAP_H=24;
export const REGION_NAMES=['Lisière des Étoiles','Désert des Cendres','Archipel des Brumes','Forêt des Échos','Canyon du Tonnerre','Ruines d’Obsidienne','Cités Suspendues','Sanctuaire de l’Éclipse','Plateau des Maîtres'];
export const BIOMES=[
 {name:'Prairies astrales',floor:['#3f754e','#558359','#4c7b53'],path:'#9c8b6a',roof:'#356b47',water:'#256c92',sky:'#0a2132',accent:'#8bdb99'},
 {name:'Sables anciens',floor:['#a68a58','#c0a76e','#ad925d'],path:'#e2c48c',roof:'#90714b',water:'#487f9c',sky:'#322339',accent:'#f2c27e'},
 {name:'Archipel',floor:['#4b8c76','#6f9d79','#438272'],path:'#b7ae8d',roof:'#317b72',water:'#347a9d',sky:'#11354d',accent:'#8addd2'},
 {name:'Bois nocturnes',floor:['#3b665f','#477267','#2d544d'],path:'#a49d83',roof:'#2e5a56',water:'#35667d',sky:'#0a2335',accent:'#a6e3c2'},
 {name:'Terres électriques',floor:['#6d687e','#837e87','#5a6274'],path:'#ac9c90',roof:'#655669',water:'#536ea3',sky:'#1d1b40',accent:'#a5baff'},
 {name:'Obsidienne',floor:['#5b5364','#736579','#564d63'],path:'#ad999d',roof:'#443b58',water:'#654971',sky:'#241b30',accent:'#ed9cbb'},
 {name:'Cités célestes',floor:['#7c909c','#95aab0','#728c9c'],path:'#ded2b1',roof:'#63879a',water:'#608fc1',sky:'#263450',accent:'#d0e7f8'},
 {name:'Éclipse',floor:['#655061','#76596b','#554052'],path:'#b99da1',roof:'#3f3450',water:'#604a87',sky:'#200d2d',accent:'#f6b8c2'},
 {name:'Hall des Maîtres',floor:['#69657b','#7a7588','#5c596e'],path:'#decfae',roof:'#47466d',water:'#7187a6',sky:'#18172f',accent:'#f2d8a2'}
];
const STORY_NPCS=[
 {id:'mara',name:'Mara',role:'Cartographe',color:'#f9d5a1',dialogue:['La route change, mais pas mes cartes.','Les voyageurs ont laissé des traces.','Le Conseil te regarde désormais.']},
 {id:'soren',name:'Soren',role:'Forgeron',color:'#90dada',dialogue:['Une bonne arme ne gagne jamais seule.','Tes recrues méritent un équipement.','Voici un métal qu’aucun marchand ne connaît.']},
 {id:'lyss',name:'Lyss',role:'Historienne',color:'#dbacf9',dialogue:['Les ruines racontent un ancien tournoi.','Le Conseil a effacé certains noms.','Le Champion se cache derrière une autre épreuve.']}
];
const QUEST_TYPES=['trainer','grass','merchant','recruit'];
export const questLabel=q=>({trainer:`Battre ${q.goal} dresseurs`,grass:`Explorer ${q.goal} zones d’herbes`,merchant:`Rencontrer ${q.goal} marchands`,recruit:`Recruter ${q.goal} sauvage(s)`})[q.type]||'Épreuve secondaire';
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
function rand(s){let x=s.rng>>>0;x^=x<<13;x^=x>>>17;x^=x<<5;s.rng=x>>>0;return (s.rng>>>0)/4294967296;}
function pick(s,arr){return arr[Math.floor(rand(s)*arr.length)];}
function shuffle(s,a){let x=[...a];for(let i=x.length-1;i>0;i--){const j=Math.floor(rand(s)*(i+1));[x[i],x[j]]=[x[j],x[i]];}return x;}
function id(s,prefix='k'){return prefix+'-'+(s.serial++).toString(36);}
const worldSafe=worlds=>WORLDS.filter(w=>worlds?.includes(w));
const isWalkable=t=>t!=='water'&&t!=='wall';
export function regionIndex(stage){return Math.min(8,Math.max(0,stage-1));}
function regionSeed(s,stage){return fnv(s.seed+':'+stage);}
export function buildRegion(seed,stage){
 const temp={rng:fnv(seed+':map:'+stage)||1234567};const biome=BIOMES[regionIndex(stage)];
 const tiles=Array.from({length:MAP_H},(_,y)=>Array.from({length:MAP_W},(_,x)=>{
  const r=rand(temp);return (y<2||y>MAP_H-3||x<2||x>MAP_W-3)?'wall':r<.067?'water':r<.18?'wall':r<.42?'grass':'ground';
 }));
 let y=Math.floor(MAP_H/2);
 const road=[];
 for(let x=2;x<MAP_W-3;x++){
  const change=rand(temp)<.29?(rand(temp)<.5?-1:1):0;y=clamp(y+change,5,MAP_H-6);
  for(const yy of [y-1,y,y+1])tiles[yy][x]='road';road.push({x,y});
 }
 // Open a guaranteed cross-route, branches and pockets at every stop.
 for(let k=0;k<8;k++){
  const anchor=road[3+k*3],up=rand(temp)<.5?-1:1,len=2+Math.floor(rand(temp)*4);
  for(let d=0;d<=len;d++)for(let dx=-1;dx<=1;dx++){
   const xx=clamp(anchor.x+dx,2,MAP_W-3),yy=clamp(anchor.y+up*d,2,MAP_H-3);
   tiles[yy][xx]='road';
  }
 }
 const features=[];let j=0;
 function put(kind,at,opts={}){
  const p=road[Math.max(0,Math.min(road.length-1,at))];features.push({id:`${stage}:${kind}:${j++}`,kind,x:p.x,y:p.y,completed:false,...opts});
 }
 put('camp',1);put('mentor',4,{npc:STORY_NPCS[(stage-1)%3].id});
 put('wild',7);put('trainer',10);put('event',13);
 put('merchant',16);put('elite',19);put('grass',22);
 put('rival',25);put('trainer',28);
 put('boss',road.length-2,{bossIndex:stage>=9?0:stage});
 // The previous region remains accessible via the left exit.
 features.push({id:stage+':portal-back',kind:'portal',x:2,y:road[0].y,completed:false});
 const foreground=[];for(let yy=2;yy<MAP_H-2;yy++)for(let xx=2;xx<MAP_W-2;xx++){
  if(tiles[yy][xx]==='ground'&&rand(temp)<.35)foreground.push({x:xx,y:yy,type:rand(temp)<.68?'tree':'stone'});
  else if(tiles[yy][xx]==='grass'&&rand(temp)<.13)foreground.push({x:xx,y:yy,type:'flowers'});
 }
 return {stage,biome:biome.name,tiles,features,foreground,road,visited:[],cleared:false};
}
function ensureRegion(s,stage=s.stage){const key=String(stage);if(!s.regions[key])s.regions[key]=buildRegion(s.seed,stage);return s.regions[key];}
function availableHeroes(s,tierMax=7){const worldHeroes=C.heroes.filter(h=>s.worlds.includes(h.universe)&&h.rarityDetail.tier<=tierMax-1);return worldHeroes.length?worldHeroes:C.heroes;}
function drawRecruitOffer(s,stage=1){const eligible=availableHeroes(s,Math.min(7,3+Math.floor(stage/2)));
 // Weighted affordable characters early; late regions offer more high-tier cards.
 const weighted=eligible.filter(h=>stage>=6?h.cost<=7:h.cost<=Math.min(7,stage+3));
 const pool=weighted.length?weighted:eligible;
 return pick(s,pool);
}
function makeCard(s,h){return {uid:id(s,'r'),cardId:h.id,level:1,gear:[],obtainedAt:s.stage};}
function makeQuest(s,stage,type,index){return {id:`q-${stage}-${index}`,stage,type,goal:type==='grass'?3:type==='trainer'?2:1,progress:0,claimed:false,reward:20+stage*8,source:STORY_NPCS[index%3].name};}
export function newGame(seed='KI-ARENA',worlds=WORLDS){const selected=worldSafe(worlds);if(!selected.length)throw Error('Choisis au moins un univers.');const v=fnv(seed)||1;
 const rivalName=['Astra','Kael','Nox','Riven','Lyra'][v%5];
 const s={version:VERSION,seed:String(seed).slice(0,90)||'KI-ARENA',rng:v,serial:1,worlds:selected,phase:'draft',stage:1,highestStage:1,trainerHp:48,maxTrainerHp:48,coins:75,badges:[],roster:[],inventory:[],regions:{},pos:{x:3,y:12},draft:{step:0,offers:[]},battle:null,pending:null,results:null,notifications:[],journal:[],rival:{name:rivalName,level:1,meetings:0,wins:0},quests:[],npcMemories:{},factions:{explorateurs:0,caravaniers:0},councilIndex:0,infinite:false,encountersWon:0};
 const reg=ensureRegion(s);s.pos={x:reg.road[0].x,y:reg.road[0].y};refreshDraft(s);return s;}
export function notify(s,message){s.notifications=[...s.notifications.slice(-5),message];}
function refreshDraft(s){const filter=availableHeroes(s,Math.min(7,2+Math.floor(s.draft.step/3)));
 let options=shuffle(s,filter.filter(h=>h.cost<=Math.max(1,Math.ceil(s.draft.step/2)+1))).slice(0,3);
 if(options.length<3)options=shuffle(s,filter.filter(h=>h.cost<=2)).slice(0,3);
 s.draft.offers=options.map(h=>h.id);
}
export function draftPick(s,cardId){if(s.phase!=='draft')return false;if(!s.draft.offers.includes(cardId))return false;
 s.roster.push(makeCard(s,C.byId.get(cardId)));s.draft.step++;
 if(s.draft.step>=10){s.phase='world';s.draft=null;makeQuestSet(s,s.stage);notify(s,'Ton deck est prêt. Pars vers les huit paliers.');}
 else refreshDraft(s);return true;}
function makeQuestSet(s,stage){if(s.quests.some(q=>q.stage===stage))return;const first=QUEST_TYPES[(stage-1)%QUEST_TYPES.length],second=QUEST_TYPES[(stage+1)%QUEST_TYPES.length];s.quests.push(makeQuest(s,stage,first,0),makeQuest(s,stage,second,1));}
function advanceQuest(s,type,amount=1){for(const q of s.quests){if(q.stage!==s.stage||q.claimed||q.type!==type)continue;q.progress=clamp(q.progress+amount,0,q.goal);if(q.progress===q.goal)notify(s,'Quête accomplie — récompense à réclamer au journal.');}}
export function claimQuest(s,qid){if(s.phase!=='world')return false;const q=s.quests.find(q=>q.id===qid);if(!q||q.claimed||q.progress<q.goal)return false;q.claimed=true;s.coins+=q.reward;s.factions.explorateurs++;notify(s,`+${q.reward} Ƶ · quête terminée`);return true;}
export function activeRegion(s){return ensureRegion(s);}
export function currentTile(s){return activeRegion(s).tiles[s.pos.y]?.[s.pos.x]||'wall';}
function beginEncounter(s,feature,kind){const stage=s.stage;
 const base=stage>=9?7:Math.min(7,2+Math.floor(stage/2));
 const pool=availableHeroes(s,base);
 let count=kind==='wild'?1:kind==='boss'?Math.min(9,4+Math.floor(stage/2)):kind==='elite'?Math.min(8,3+Math.floor(stage/3)):kind==='rival'?Math.min(7,3+Math.floor(stage/2)):2+Math.floor(stage/3);
 if(kind==='council')count=7;
 const ordered=shuffle(s,pool.filter(h=>kind==='wild'?h.cost<=base:kind==='trainer'?h.cost<=base:h.cost<=base+1));
 const enemies=Array.from({length:count},(_,i)=>makeCard(s,ordered[i%ordered.length]||drawRecruitOffer(s,stage)));
 const trainer={kind,name:kind==='wild'?'Rencontre sauvage':kind==='rival'?s.rival.name:kind==='elite'?'Sentinelle élite':kind==='boss'?(stage>9?`Gardien de l’Infini ${stage-9}`:`Gardien ${stage}/8`):kind==='council'?['Maître des Lames','Maître des Ombres','Maître des Étoiles','Maître du Temps','Champion'][s.councilIndex]:'Dresseur errant'};
 const encounter={kind,featureId:feature.id,trainer,wildId:kind==='wild'?enemies[0].cardId:null};
 s.battle=createBattle(s,enemies,trainer,encounter);s.phase='battle';notify(s,`${trainer.name} te défie !`);return {ok:true,type:'battle'};
}
export function interactFeature(s,featureId){if(s.phase!=='world')return {ok:false};const r=activeRegion(s);const feature=r.features.find(f=>f.id===featureId);if(!feature)return {ok:false};if(Math.abs(feature.x-s.pos.x)+Math.abs(feature.y-s.pos.y)>2)return {ok:false,reason:'Approche-toi de ce lieu.'};
 if(feature.completed&&!['merchant','mentor','camp','portal','boss'].includes(feature.kind))return {ok:false,reason:'Déjà terminé.'};
 switch(feature.kind){
  case 'camp':s.trainerHp=clamp(s.trainerHp+Math.round(s.maxTrainerHp*.45),0,s.maxTrainerHp);notify(s,'Repos — tes PV de dresseur remontent.');return {ok:true,type:'camp'};
  case 'merchant':advanceQuest(s,'merchant');s.pending={type:'merchant',featureId};return {ok:true,type:'merchant'};
  case 'mentor':{
   const npc=STORY_NPCS.find(n=>n.id===feature.npc)||STORY_NPCS[0],meetings=s.npcMemories[npc.id]||0;s.npcMemories[npc.id]=meetings+1;
   s.pending={type:'npc',npc:npc.name,text:npc.dialogue[Math.min(meetings,2)],featureId};return {ok:true,type:'npc'};
  }
  case 'event':s.pending={type:'event',featureId,choices:[{id:'investigate',label:'Explorer les ruines',detail:'Butin ou embuscade'},{id:'study',label:'Étudier les signes',detail:'Une quête avance, un secret se révèle'}]};return {ok:true,type:'event'};
  case 'portal':{
   if(s.stage===1)return {ok:false,reason:'Aucune région précédente.'};s.stage--;const prev=ensureRegion(s);s.pos={x:prev.road[prev.road.length-2].x,y:prev.road[prev.road.length-2].y};notify(s,`Retour : ${REGION_NAMES[regionIndex(s.stage)]}`);return {ok:true,type:'portal'};
  }
  case 'boss':if(r.cleared){if(s.stage>=9){s.pending={type:'finale'};return {ok:true,type:'finale'};}return nextRegion(s);}if(s.stage===9)return beginEncounter(s,feature,'council');return beginEncounter(s,feature,'boss');
  case 'rival':if(![2,4,6,8].includes(s.stage))return {ok:false,reason:'Le rival n’est pas là.'};return beginEncounter(s,feature,'rival');
  case 'wild':case 'grass':return beginEncounter(s,feature,'wild');
  case 'trainer':return beginEncounter(s,feature,'trainer');
  case 'elite':return beginEncounter(s,feature,'elite');
 }
 return {ok:false};
}
export function nearestFeature(s,distance=2){const r=activeRegion(s);return r.features.filter(f=>(f.kind!=='portal'||s.stage>1)&&(!f.completed||['merchant','mentor','camp','portal','boss'].includes(f.kind))).map(f=>({...f,d:Math.abs(f.x-s.pos.x)+Math.abs(f.y-s.pos.y)})).filter(f=>f.d<=distance).sort((a,b)=>a.d-b.d)[0]||null;}
export function move(s,dx,dy){if(s.phase!=='world'||Math.abs(dx)+Math.abs(dy)!==1)return false;const r=activeRegion(s),x=s.pos.x+dx,y=s.pos.y+dy;if(x<1||y<1||y>=MAP_H-1||x>=MAP_W-1||!isWalkable(r.tiles[y][x]))return false;s.pos={x,y};const key=`${x},${y}`;if(!r.visited.includes(key))r.visited.push(key);
 s.steps=(s.steps||0)+1;
 if(r.tiles[y][x]==='grass'){
  advanceQuest(s,'grass');
  if(s.steps>3&&rand(s)<(.095+Math.min(.07,s.stage*.006))){
   const feature={id:`${s.stage}:grass-random:${s.steps}`,kind:'wild',x,y,completed:false};r.features.push(feature);beginEncounter(s,feature,'wild');
  }
 }
 return true;}
export function resolveEvent(s,choice){if(s.phase!=='world'||s.pending?.type!=='event')return false;const f=activeRegion(s).features.find(x=>x.id===s.pending.featureId);if(!f)return false;f.completed=true;
 if(choice==='investigate'){
  if(rand(s)<.6){const loot=pick(s,C.items.filter(x=>s.worlds.includes(x.universe)&&x.rarityDetail.tier<4));s.inventory.push({uid:id(s,'i'),itemId:loot.id});notify(s,`Trouvé : ${loot.name}`);}
  else {s.trainerHp=Math.max(1,s.trainerHp-5);notify(s,'Piège ancien : -5 PV dresseur.');}
 }else{s.coins+=12;s.factions.explorateurs++;notify(s,'Secret découvert : +12 Ƶ, réputation +1.');}
 s.pending=null;return true;
}
export function closePending(s){if(s.phase==='world')s.pending=null;}
export function shopItems(s){const own=C.items.filter(g=>s.worlds.includes(g.universe)&&g.rarityDetail.tier<=Math.min(6,1+Math.ceil(s.stage/2)));return own.filter((_,i)=>fnv(s.seed+':shop:'+s.stage+':'+i)%13===0).slice(0,8);}
export function buyItem(s,itemId){if(s.phase!=='world'||s.pending?.type!=='merchant')return false;const item=shopItems(s).find(i=>i.id===itemId);if(!item)return false;const price=10+item.rarityDetail.tier*9;if(s.coins<price)return false;s.coins-=price;s.inventory.push({uid:id(s,'i'),itemId});notify(s,`Acheté : ${item.name}`);return true;}
export function equipItem(s,itemUid,cardUid){if(s.phase!=='world')return false;const i=s.inventory.find(x=>x.uid===itemUid),c=s.roster.find(x=>x.uid===cardUid);if(!i||!c)return false;const item=C.byItem.get(i.itemId);if(item.category==='consommable')return false;if(c.gear.length>=2)return false;c.gear.push(i.itemId);s.inventory=s.inventory.filter(x=>x.uid!==itemUid);notify(s,`Équipement attribué à ${C.byId.get(c.cardId).name}`);return true;}
export function useCampItem(s,itemUid){if(s.phase!=='world')return false;const i=s.inventory.find(x=>x.uid===itemUid),item=i&&C.byItem.get(i.itemId);if(!item||item.category!=='consommable')return false;s.trainerHp=clamp(s.trainerHp+12+item.rarityDetail.tier*4,0,s.maxTrainerHp);s.inventory=s.inventory.filter(x=>x.uid!==itemUid);notify(s,'Soin du dresseur utilisé.');return true;}
export function nextRegion(s){if(s.phase!=='world')return {ok:false};const r=activeRegion(s);if(!r.cleared)return {ok:false,reason:'Vaincs le gardien.'};
 if(s.stage>=9){s.infinite=true;s.stage++;}else s.stage++;
 s.highestStage=Math.max(s.highestStage,s.stage);const next=ensureRegion(s);s.pos={x:next.road[0].x,y:next.road[0].y};s.trainerHp=clamp(s.trainerHp+15,0,s.maxTrainerHp);s.maxTrainerHp=48+Math.floor(s.stage/2)*3;s.trainerHp=clamp(s.trainerHp,0,s.maxTrainerHp);
 makeQuestSet(s,s.stage);notify(s,`Nouvelle région : ${s.stage<=9?REGION_NAMES[regionIndex(s.stage)]:`Infini ${s.stage-9}`}`);return {ok:true};}
// ===== battle =====
const BASE_HP=48;
function unitSkills(u){return [...C.byId.get(u.cardId).battleSkills,...(u.gear||[]).flatMap(id=>C.byItem.get(id)?.battleSkills||[])];}
function makeCombatUnit(s,card,team){const h=C.byId.get(card.cardId);const gear=card.gear.map(id=>C.byItem.get(id)).filter(Boolean);const extra=gear.reduce((a,g)=>a+g.rarityDetail.tier,0);
 const hp=h.hp35+extra*3+(card.level-1)*3,atk=h.attack35+extra+(card.level-1);
 return {uid:card.uid,cardId:h.id,team,hp,maxHp:hp,atk,spd:h.speed35,shield:0,poison:0,bleed:0,burn:0,weak:0,slow:0,stun:0,taunt:0,cloak:0,marks:0,bonusAttack:0,cooldowns:{},skillUsed:false,gear:card.gear};}
function createBattle(s,enemies,trainer,encounter){let units=s.roster.map(x=>({...x}));const b={round:1,gold:1,maxGold:1,playerHp:s.trainerHp,enemyHp:trainer.kind==='boss'?65+s.stage*9:trainer.kind==='council'?105+s.stage*6:trainer.kind==='elite'?58+s.stage*6:trainer.kind==='rival'?62+s.stage*5:34+s.stage*5,enemyMaxHp:trainer.kind==='boss'?65+s.stage*9:trainer.kind==='council'?105+s.stage*6:trainer.kind==='elite'?58+s.stage*6:trainer.kind==='rival'?62+s.stage*5:34+s.stage*5,phase:'prepare',trainer,encounter,
  playerDeck:shuffle(s,units.map(x=>x.uid)),enemyDeck:shuffle(s,enemies.map(x=>x.uid)),
  playerDiscard:[],enemyDiscard:[],hand:[],enemyHand:[],board:[],enemyBoard:[],dead:[],enemyDead:[],selectedSkills:{},usedItem:false,logs:[],enemyCards:enemies,playerCards:units,finished:false};
 draw(s,b,'player',3);draw(s,b,'enemy',3);return b;}
function draw(s,b,team,count){const hand=team==='player'?b.hand:b.enemyHand;const deck=team==='player'?b.playerDeck:b.enemyDeck;const discard=team==='player'?b.playerDiscard:b.enemyDiscard;
 for(let i=0;i<count&&hand.length<7;i++){
  if(!deck.length&&discard.length){deck.push(...shuffle(s,discard.splice(0)));}
  if(deck.length)hand.push(deck.shift());
 }
}
function cardFrom(b,uid,team){return (team==='player'?b.playerCards:b.enemyCards).find(c=>c.uid===uid);}
const fieldByTeam=(b,team)=>team==='player'?b.board:b.enemyBoard;
function log(b,message){b.logs.push(message);if(b.logs.length>100)b.logs=b.logs.slice(-100);}
export function deploy(s,uid){const b=s.battle;if(s.phase!=='battle'||b.phase!=='prepare')return false;const idx=b.hand.indexOf(uid),card=cardFrom(b,uid,'player');if(idx<0||!card||b.board.length>=5)return false;const h=C.byId.get(card.cardId);if(h.cost>b.gold)return false;b.gold-=h.cost;b.hand.splice(idx,1);const unit=makeCombatUnit(s,card,'player');b.board.push(unit);log(b,`${h.name} arrive sur le terrain.`);return true;}
export function chooseSkill(s,uid,index){const b=s.battle;if(s.phase!=='battle'||b.phase!=='prepare')return false;const unit=b.board.find(u=>u.uid===uid);if(!unit)return false;const skill=unitSkills(unit)[index];if(!skill||skill.trigger!=='active'||(unit.cooldowns[skill.id]||0)>0)return false;b.selectedSkills[uid]=index;return true;}
export function useBattleItem(s,itemUid){const b=s.battle;if(s.phase!=='battle'||b.phase!=='prepare'||b.usedItem)return false;const itemRef=s.inventory.find(x=>x.uid===itemUid),item=itemRef&&C.byItem.get(itemRef.itemId);if(!item||item.category!=='consommable')return false;b.usedItem=true;s.inventory=s.inventory.filter(x=>x.uid!==itemUid);b.playerHp=clamp(b.playerHp+12+item.rarityDetail.tier*3,0,s.maxTrainerHp);log(b,`Objet utilisé : ${item.name} · dresseur soigné.`);return true;}
function aiDeploy(s,b){const mana=Math.min(10,b.round),hand=b.enemyHand;let spent=0;while(hand.length&&b.enemyBoard.length<5){const options=hand.filter(uid=>{const c=cardFrom(b,uid,'enemy');return c&&C.byId.get(c.cardId).cost<=mana-spent;}).sort((u,v)=>C.byId.get(cardFrom(b,v,'enemy').cardId).cost-C.byId.get(cardFrom(b,u,'enemy').cardId).cost);
  if(!options.length)break;const uid=options[0],card=cardFrom(b,uid,'enemy');b.enemyBoard.push(makeCombatUnit(s,card,'enemy'));hand.splice(hand.indexOf(uid),1);spent+=C.byId.get(card.cardId).cost;
 }
}
function living(board){return board.filter(u=>u.hp>0);}
function foeBoard(b,u){return u.team==='player'?b.enemyBoard:b.board;}
function allyBoard(b,u){return u.team==='player'?b.board:b.enemyBoard;}
function target(s,b,u){let a=living(foeBoard(b,u));if(!a.length)return null;const provoking=a.filter(t=>t.taunt>0);if(provoking.length)a=provoking;const visible=a.filter(t=>t.cloak<=0);if(visible.length)a=visible;return pick(s,a);}
function hit(s,b,u,t,dmg,indirect=false){if(!t||t.hp<=0)return;let val=Math.max(1,Math.round(dmg));if(t.shield>0){const abs=Math.min(t.shield,val);t.shield-=abs;val-=abs;}
 if(val>0)t.hp=Math.max(0,t.hp-val);
 if(t.hp<=0){log(b,`${C.byId.get(t.cardId).name} est K.O. — perdu définitivement.`);if(t.team==='player'){if(!b.dead.includes(t.uid))b.dead.push(t.uid);}else if(!b.enemyDead.includes(t.uid))b.enemyDead.push(t.uid);}
 if(!indirect&&t.hp>0){for(const skill of unitSkills(t).filter(k=>k.trigger==='hurt'))skillApply(s,b,t,skill,u);}
}
function applyStatus(t,key,value){if(t?.hp>0)t[key]=Math.max(t[key]||0,value);}
function skillApply(s,b,u,k,enemy=null){const op=k.op;const targetEnemy=enemy&&enemy.hp>0?enemy:target(s,b,u);const allies=living(allyBoard(b,u));
 const t=targetEnemy;const n=1+(C.byId.get(u.cardId).rarityDetail.tier>=4?1:0);
 switch(op){
  case 'poison':case 'poison_cloud':applyStatus(t,'poison',2+n);break;
  case 'bleed':applyStatus(t,'bleed',2+n);break;
  case 'burn':applyStatus(t,'burn',2+n);break;
  case 'slow':case 'gravity':applyStatus(t,'slow',2);break;
  case 'weaken':applyStatus(t,'weak',2);break;
  case 'mark':case 'expose':applyStatus(t,'marks',2);break;
  case 'stun':case 'time_stop':case 'silence':applyStatus(t,'stun',1);break;
  case 'shield':case 'ward':u.shield+=4+n*2;break;
  case 'bastion':for(const a of allies)a.shield+=3+n;break;
  case 'heal':case 'aid':case 'purify':{
   const a=[...allies].sort((a,b)=>(a.hp/a.maxHp)-(b.hp/b.maxHp))[0]||u;
   a.hp=Math.min(a.maxHp,a.hp+5+n*4);if(op==='purify'){a.poison=0;a.burn=0;a.bleed=0;a.weak=0;a.stun=0;}break;
  }
  case 'mend':u.hp=Math.min(u.maxHp,u.hp+2+n*2);break;
  case 'haste':u.haste=2;break;
  case 'rally':case 'inspire':for(const a of allies)a.rally=2;break;
  case 'retaliate':case 'counter':if(t)hit(s,b,u,t,Math.max(1,Math.round(u.atk*.32)),true);break;
  case 'leech':u.hp=Math.min(u.maxHp,u.hp+Math.max(2,Math.round(u.atk*.15)));break;
  case 'drain':if(t){t.atk=Math.max(1,t.atk-1);u.atk+=1;}break;
  case 'taunt':case 'provoke':u.taunt=2;break;
  case 'cloak':case 'stealth':u.cloak=1;break;
  case 'double':case 'echo':u.bonusAttack=Math.min(1,u.bonusAttack+1);break;
  case 'pierce':case 'rupture':case 'shatter':if(t)t.shield=Math.max(0,t.shield-4-n*2);break;
  case 'execute':if(t&&t.hp<t.maxHp*.45)hit(s,b,u,t,5+n*2,true);break;
  case 'protect':u.shield+=Math.max(5,Math.round(u.maxHp*.13));break;
  case 'reap':if(t&&t.hp<=0)u.atk+=2;break;
 }
}
function beginEffects(s,b){for(const u of [...b.board,...b.enemyBoard]){
  if(u.hp<=0)continue;for(const key of ['poison','bleed','burn'])if(u[key]>0){hit(s,b,u,u,Math.max(1,Math.round(u.maxHp*(key==='bleed'?.06:.045))),true);u[key]--;}
  if(u.hp<=0)continue;
  for(const k of unitSkills(u).filter(k=>k.trigger==='start'))skillApply(s,b,u,k);
 }
}
function executeActive(s,b){for(const u of [...b.board,...b.enemyBoard]){
  if(u.hp<=0)continue;const skills=unitSkills(u);const selected=u.team==='player'?b.selectedSkills[u.uid]:skills.findIndex(k=>k.trigger==='active'&&!(u.cooldowns[k.id]>0));
  const k=skills[selected];if(k&&k.trigger==='active'&&!(u.cooldowns[k.id]>0)){
   skillApply(s,b,u,k);u.cooldowns[k.id]=k.cooldown+1;
   log(b,`${C.byId.get(u.cardId).name} · ${k.name}`);
  }
 }
}
function turnAttack(s,b,u){if(u.hp<=0)return;if(u.stun>0){log(b,`${C.byId.get(u.cardId).name} est interrompu.`);return;}
 const t=target(s,b,u),h=C.byId.get(u.cardId);if(!t){const direct=h.rarityDetail.direct;if(u.team==='player')b.enemyHp=Math.max(0,b.enemyHp-direct);else b.playerHp=Math.max(0,b.playerHp-direct);log(b,`${h.name} frappe directement le dresseur : ${direct}.`);return;}
 let atk=Math.max(1,Math.round(u.atk*.49))+(u.rally?2:0)-(u.weak?2:0)+(t.marks?2:0);if(u.cloak){atk+=2;u.cloak=0;}hit(s,b,u,t,atk);
 log(b,`${h.name} attaque ${C.byId.get(t.cardId).name} (${atk}).`);
 for(const k of unitSkills(u).filter(k=>k.trigger==='attack'))skillApply(s,b,u,k,t);
 if(u.bonusAttack>0&&u.hp>0&&b.playerHp>0&&b.enemyHp>0){u.bonusAttack=0;const t2=target(s,b,u);if(t2){hit(s,b,u,t2,Math.round(atk*.45));log(b,`${h.name} déclenche une seconde frappe.`);} }
}
function decrement(b){for(const u of [...b.board,...b.enemyBoard]){
  for(const k of ['weak','slow','taunt','marks','haste','rally','cloak','stun'])if(u[k]>0)u[k]--;
  for(const key of Object.keys(u.cooldowns))if(u.cooldowns[key]>0)u.cooldowns[key]--;
 }
}
export function resolveRound(s){if(s.phase!=='battle'||s.battle?.phase!=='prepare')return false;const b=s.battle;aiDeploy(s,b);b.phase='resolving';const initial=b.logs.length;
 beginEffects(s,b);executeActive(s,b);
 const all=[...b.board,...b.enemyBoard].filter(u=>u.hp>0).sort((a,b)=>(b.spd+(b.haste?20:0)-(b.slow?12:0))-(a.spd+(a.haste?20:0)-(a.slow?12:0))||a.uid.localeCompare(b.uid));
 for(const u of all){if(b.playerHp<=0||b.enemyHp<=0)break;turnAttack(s,b,u);}
 decrement(b);b.board=living(b.board);b.enemyBoard=living(b.enemyBoard);b.selectedSkills={};b.logs=b.logs.slice(-25);
 if(b.playerHp<=0||b.enemyHp<=0||b.round>=50){finishBattle(s,b.enemyHp<=0&&b.playerHp>0);return true;}
 b.round++;b.maxGold=Math.min(10,b.round);b.gold=b.maxGold;b.usedItem=false;b.phase='prepare';
 draw(s,b,'player',1);draw(s,b,'enemy',1);
 if(b.round===50)log(b,'Limite des 50 rounds : départage aux PV.');return true;}
function finishBattle(s,won){const b=s.battle;if(!b)return;
 const priorSize=s.roster.length;
 s.roster=s.roster.filter(c=>!b.dead.includes(c.uid));s.trainerHp=clamp(b.playerHp,0,s.maxTrainerHp);
 if(b.round>=50&&b.playerHp>0&&b.enemyHp>0)won=(b.playerHp/s.maxTrainerHp)>(b.enemyHp/b.enemyMaxHp); // timed fight by relative remaining HP
 const encounter=b.encounter,region=activeRegion(s),feature=region.features.find(f=>f.id===encounter.featureId);
 if(!won||s.trainerHp<=0||s.roster.length===0){s.phase='game-over';s.results={victory:false,reason:s.roster.length===0?'Toutes les recrues ont péri.':'Dresseur vaincu.',dead:priorSize-s.roster.length,rounds:b.round};s.battle=null;return;}
 if(feature)feature.completed=true;s.encountersWon++;
 if(encounter.kind==='trainer')advanceQuest(s,'trainer');
 if(encounter.kind==='rival'){s.rival.meetings++;s.rival.level++;s.rival.wins++;}
 if(encounter.kind==='boss'){
  region.cleared=true;if(!s.badges.includes(s.stage))s.badges.push(s.stage);
  notify(s,`Gardien vaincu · sceau ${s.stage}/8.`);
 }
 if(encounter.kind==='council'){
  s.councilIndex++;
  if(s.councilIndex>=5){region.cleared=true;s.infinite=true;s.phase='victory';s.results={victory:true,reason:'Champion vaincu — mode infini débloqué.'};s.battle=null;return;}
  else{if(feature)feature.completed=false;notify(s,`Conseil : ${s.councilIndex}/5 vaincus.`);}
 }
 s.phase='reward';
 const pool=availableHeroes(s,Math.min(7,3+Math.floor(s.stage/2)));
 const choices=shuffle(s,pool).slice(0,3).map(c=>c.id);
 s.pending={type:'reward',featureId:encounter.featureId,kind:encounter.kind,worldOffer:encounter.wildId||null,choices,gold:12+s.stage*5,dead:priorSize-s.roster.length};
 s.coins+=12+s.stage*5;s.battle=null;
}
export function chooseReward(s,choice){if(s.phase!=='reward'||s.pending?.type!=='reward')return false;
 if(choice==='none'){s.pending=null;s.phase='world';return true;}
 if(choice==='wild'){
  const h=C.byId.get(s.pending.worldOffer);if(!h)return false;
  const chance=clamp(.92-h.rarityDetail.tier*.09,.30,.9);
  if(rand(s)<chance){s.roster.push(makeCard(s,h));advanceQuest(s,'recruit');notify(s,`${h.name} rejoint ton deck !`);}
  else notify(s,`${h.name} refuse le pacte. Tu peux reprendre la route.`);
 }else if(s.pending.choices.includes(choice)){
  const h=C.byId.get(choice);s.roster.push(makeCard(s,h));notify(s,`${h.name} rejoint le deck.`);
 }else return false;
 s.pending=null;s.phase='world';return true;
}
export function continueInfinite(s){if(s.phase!=='victory')return false;s.phase='world';s.results=null;const r=activeRegion(s);r.cleared=true;return nextRegion(s).ok;}
export function saveGame(s,storage=localStorage){if(s.version!==VERSION)throw Error('Sauvegarde incompatible.');storage.setItem(SAVE_KEY,JSON.stringify(s));}
export function loadGame(storage=localStorage){const src=storage.getItem(SAVE_KEY);if(!src)return null;const s=JSON.parse(src);if(s?.version!==VERSION)throw Error('Sauvegarde incompatible.');return s;}
export function resetGame(storage=localStorage){storage.removeItem(SAVE_KEY);}
export function hero(uidOrId,s){let id=uidOrId;if(s?.roster)id=s.roster.find(r=>r.uid===uidOrId)?.cardId||uidOrId;return C.byId.get(id);}
export function itemInfo(id){return C.byItem.get(id);}
export function combatSkills(u){return unitSkills(u);}
export function allData(){return C;}
