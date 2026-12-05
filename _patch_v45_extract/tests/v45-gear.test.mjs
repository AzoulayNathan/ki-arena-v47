import test from 'node:test';
import assert from 'node:assert/strict';
import * as E from '../src/v40/engine.js';

test('V45: non-consumable gear exposes base stat boosts',()=>{
  const c=E.catalog(['DB']);
  const samples=c.items.filter(g=>g.category!=='consommable').slice(0,40);
  assert.ok(samples.length>10);
  for(const g of samples){
    assert.ok(g.baseBoosts && typeof g.baseBoosts.atk==='number',g.id);
    assert.ok(Array.isArray(g.boostSummary),g.id);
  }
  assert.ok(samples.some(g=>g.baseBoosts.atk>0));
  assert.ok(samples.some(g=>g.baseBoosts.hp>0 || g.baseBoosts.speed>0));
});

test('V45: equippedCard applies weapon and armor boosts to ATQ/PV/VIT',()=>{
  const c=E.catalog(['DB']);
  const hero=c.heroes[0];
  const weapon=c.items.find(g=>g.category==='arme' && (g.baseBoosts.atk>0 || g.baseBoosts.speed>0));
  const armor=c.items.find(g=>g.category==='armure' && (g.baseBoosts.hp>0 || g.baseBoosts.speed>0));
  assert.ok(weapon && armor);
  const run={worlds:['DB'],units:[E.unit(hero)],items:[{uid:'w1',cardId:weapon.id,finish:'gold'},{uid:'a1',cardId:armor.id,finish:'white'}],relics:[],activeRelics:[]};
  run.units[0].weapon='w1';run.units[0].armor='a1';
  const equipped=E.equippedCard(run,run.units[0]);
  assert.ok(equipped.attack>=run.units[0].attack,`ATQ ${equipped.attack} < ${run.units[0].attack}`);
  assert.ok(equipped.maxHp>=run.units[0].maxHp,`PV ${equipped.maxHp} < ${run.units[0].maxHp}`);
  assert.ok(equipped.speed>=run.units[0].speed,`VIT ${equipped.speed} < ${run.units[0].speed}`);
  assert.ok(equipped.gearBoosts.atk + equipped.gearBoosts.hp + equipped.gearBoosts.speed > 0);
});
