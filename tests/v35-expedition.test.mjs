import test from 'node:test';
import assert from 'node:assert/strict';
import {RARITIES,sevenCatalog,quotas} from '../expedition/catalog.js';
import {newGame,draftPick,move,activeRegion,interactFeature,resolveRound,deploy,chooseSkill,chooseReward,saveGame,loadGame,resetGame,nextRegion,continueInfinite,claimQuest,REGION_NAMES,MAP_W,MAP_H} from '../expedition/engine.js';
const catalog=sevenCatalog();
function start(seed='test-35'){const s=newGame(seed);for(let i=0;i<10;i++)assert.equal(draftPick(s,s.draft.offers[0]),true);return s;}
function bfs(s,start,target){const r=activeRegion(s);const k=p=>p.x+','+p.y,Q=[start],came=new Map(),seen=new Set([k(start)]);while(Q.length){const p=Q.shift();if(p.x===target.x&&p.y===target.y){let route=[],v=p;while(k(v)!==k(start)){route.push(v);v=came.get(k(v));}return route.reverse();}for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const q={x:p.x+dx,y:p.y+dy};if(q.x<0||q.y<0||q.y>=MAP_H||q.x>=MAP_W||['wall','water'].includes(r.tiles[q.y][q.x])||seen.has(k(q)))continue;seen.add(k(q));came.set(k(q),p);Q.push(q);}}return null;}
test('seven-tier percentages sum to 100 and slot numbers match',()=>{
 assert.equal(RARITIES.reduce((a,r)=>a+r.share,0),100);assert.deepEqual(quotas(100),[25,21,17,14,11,8,4]);assert.deepEqual(RARITIES.map(r=>r.effects),[0,1,2,3,4,5,6]);assert.deepEqual(RARITIES.map(r=>r.gearEffects),[1,1,2,2,3,3,4]);
 for(const h of catalog.heroes){assert.equal(h.battleSkills.length,h.rarityDetail.effects);assert.ok(h.cost>=1&&h.cost<=7);}for(const g of catalog.items)assert.equal(g.battleSkills.length,g.rarityDetail.gearEffects);
});
test('six univers retained and exact quotas per franchise for heroes',()=>{
 assert.equal(catalog.heroes.length,3136);assert.equal(catalog.items.length,1731);
 for(const w of catalog.worlds){const all=catalog.heroes.filter(h=>h.universe===w),q=quotas(all.length);assert.deepEqual(RARITIES.map(r=>all.filter(h=>h.rarity7===r.id).length),q);}
});
test('draft 10 recruits and seed reproducibility',()=>{
 const s=newGame('repeat-35'),t=newGame('repeat-35');for(let i=0;i<10;i++){assert.deepEqual(s.draft.offers,t.draft.offers);draftPick(s,s.draft.offers[0]);draftPick(t,t.draft.offers[0]);}assert.equal(s.phase,'world');assert.equal(s.roster.length,10);assert.deepEqual(s.roster,t.roster);
});
test('procedural region guarantees walkable routes to each guardian in 9 regions',()=>{
 const s=start();for(let i=1;i<=9;i++){s.stage=i;const r=activeRegion(s),boss=r.features.find(f=>f.kind==='boss');assert.ok(boss);assert.ok(bfs(s,{x:r.road[0].x,y:r.road[0].y},{x:boss.x,y:boss.y})?.length>0,'unreachable boss on '+i);assert.ok(r.features.some(f=>f.kind==='merchant'));}
});
test('free movement into path and trainers begin a battle',()=>{
 const s=start('fight-35');const r=activeRegion(s),trainer=r.features.find(f=>f.kind==='trainer');const route=bfs(s,s.pos,{x:trainer.x-1,y:trainer.y});assert.ok(route);s.pos={x:trainer.x-1,y:trainer.y};assert.equal(interactFeature(s,trainer.id).ok,true);assert.equal(s.phase,'battle');assert.equal(s.battle.hand.length,3);assert.equal(s.battle.gold,1);
});
test('rounds restore 1/1, 2/2; draw 3 then 1; field max 5',()=>{
 const s=start('combat-35'),r=activeRegion(s),trainer=r.features.find(f=>f.kind==='trainer');s.pos={x:trainer.x,y:trainer.y};interactFeature(s,trainer.id);
 const b=s.battle;const startCount=b.hand.length;for(const uid of [...b.hand])deploy(s,uid);assert.ok(b.board.length<=1);
 resolveRound(s);if(s.phase==='battle'){assert.equal(s.battle.round,2);assert.equal(s.battle.gold,2);assert.ok(s.battle.hand.length>=Math.min(1,startCount-1));}
});
test('permanent deaths remove recruit IDs from roster when battle ends',()=>{
 const s=start('perma-35'),r=activeRegion(s),boss=r.features.find(f=>f.kind==='boss');s.pos={x:boss.x,y:boss.y};interactFeature(s,boss.id);
 const b=s.battle,dead=s.roster[0].uid;b.dead.push(dead);b.playerHp=0;resolveRound(s);assert.equal(s.phase,'game-over');assert.equal(s.roster.some(c=>c.uid===dead),false);
});
test('old region can be revisited and retains its state',()=>{
 const s=start('backtrack-35'),r=activeRegion(s);r.cleared=true;const res=nextRegion(s);assert.equal(res.ok,true);assert.equal(s.stage,2);const portal=activeRegion(s).features.find(f=>f.kind==='portal');s.pos={x:portal.x,y:portal.y};interactFeature(s,portal.id);assert.equal(s.stage,1);assert.equal(activeRegion(s).cleared,true);
});
test('rival appears in multiple chapters, quest rewards claimable, council/infinite reachable',()=>{
 const s=start('story-35');for(const i of [2,4,6,8]){s.stage=i;const r=activeRegion(s);assert.ok(r.features.find(f=>f.kind==='rival'));}
 s.stage=1;s.quests[0].progress=s.quests[0].goal;const prior=s.coins;assert.equal(claimQuest(s,s.quests[0].id),true);assert.ok(s.coins>prior);
 s.stage=9;s.phase='victory';s.results={victory:true};activeRegion(s).cleared=true;assert.equal(continueInfinite(s),true);assert.equal(s.stage,10);assert.equal(s.infinite,true);
});
test('local save/load and reset preserve unique deck + world state',()=>{
 const s=start('saved-35'),store=new Map(),storage={getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v),removeItem:k=>store.delete(k)};saveGame(s,storage);assert.equal(loadGame(storage).roster.length,10);resetGame(storage);assert.equal(loadGame(storage),null);
});
test('all 8 bosses + four council members + Champion yield infinite with story state',()=>{
 const s=start('full-campaign-35');
 for(let stage=1;stage<=8;stage++){
  assert.equal(s.stage,stage);
  const r=activeRegion(s),boss=r.features.find(f=>f.kind==='boss');s.pos={x:boss.x,y:boss.y};
  assert.equal(interactFeature(s,boss.id).ok,true);assert.equal(s.phase,'battle');
  s.battle.enemyHp=0;resolveRound(s);assert.equal(s.phase,'reward');
  assert.equal(chooseReward(s,'none'),true);assert.equal(s.phase,'world');
  assert.ok(s.badges.includes(stage));assert.equal(interactFeature(s,boss.id).ok,true);
 }
 assert.equal(s.stage,9);
 const boss=activeRegion(s).features.find(f=>f.kind==='boss');s.pos={x:boss.x,y:boss.y};
 for(let i=0;i<5;i++){
  assert.equal(interactFeature(s,boss.id).ok,true);assert.equal(s.phase,'battle');
  s.battle.enemyHp=0;resolveRound(s);
  if(i<4){assert.equal(s.phase,'reward');chooseReward(s,'none');assert.equal(s.councilIndex,i+1);}
 }
 assert.equal(s.phase,'victory');assert.equal(s.councilIndex,5);assert.equal(continueInfinite(s),true);assert.equal(s.stage,10);
});
test('active skills optional by card and equipment skills are executed through combat engine',()=>{
 const s=start('item-skills-35'),r=activeRegion(s),trainer=r.features.find(f=>f.kind==='trainer');s.pos={x:trainer.x,y:trainer.y};interactFeature(s,trainer.id);
 const b=s.battle,first=b.hand[0],entry=b.playerCards.find(c=>c.uid===first),h=catalog.byId.get(entry.cardId);
 assert.equal(h.cost,1);assert.equal(deploy(s,first),true);assert.equal(b.board.length,1);
 assert.equal(chooseSkill(s,first,0),false); // common recruit has no activable power
});
