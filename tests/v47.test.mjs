import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as E from '../src/v40/engine.js';
import {gearArt40} from '../src/v40/art.js';
import {relicCardEffects36} from '../src/v36/relic-effects.js';
import {cinemaCard,RANKS} from '../src/v47/cards.js';
import {attackProfile,atmosphere,rankOf,packColors} from '../src/v47/experience.js';
import {RECOVERED_ART} from '../src/v47/recovered-art.js';
test('All active cards render with correct local art, actual stats and effects',()=>{
 const c=E.all();let count=0;
 for(const h of [...c.heroes,...c.items,...c.relics]){
  const art=h.category||h.params?gearArt40({...h,category:h.category||'relique'}):h.portrait;
  assert.ok(art&&fs.existsSync(art),h.id+' '+art);
  const fx=h.params?relicCardEffects36(h):h.effects||[];
  const markup=cinemaCard(h,{art,effects:fx});
  assert.equal((markup.match(/data-stat=/g)||[]).length,3,h.id);
  assert.equal((markup.match(/class="cin47-effect e-/g)||[]).length,fx.length,h.id);
  assert.ok(markup.includes('cin47-art'),h.id);
  assert.ok(!markup.includes('KI/4'),h.id);count++;
 }
 assert.equal(count,4788);
});
test('21 rarity and material combinations retain the same stat layout',()=>{
 const h=E.all().heroes[0];for(const [i,rarity] of RANKS.entries())for(const finish of ['black','white','gold']){
  const html=cinemaCard({...h,rarity,rarity7:rarity},{finish,art:h.portrait,effects:h.effects});
  assert.ok(html.includes('rank-'+(i+1)+' material-'+finish));
  assert.ok(html.indexOf('data-stat="atk"')<html.indexOf('data-stat="hp"'));
  assert.ok(html.indexOf('data-stat="hp"')<html.indexOf('data-stat="vit"'));
 }
});
test('Equipment boost percentages and current HP are reflected in the card face',()=>{
 const g=E.all().items.find(x=>x.baseBoosts?.atk>0);
 const html=cinemaCard(g,{art:gearArt40(g),effects:g.effects});
 assert.ok(html.includes('+'+g.baseBoosts.atk+'%'));
 const h=E.all().heroes[0];
 assert.match(cinemaCard(h,{unit:{attack:81,hp:19,speed:14}}),/data-stat="hp">19</);
});
test('Combat profiles distinguish actual tactical and gear events',()=>{
 const h={universe:'DB',rarity:'legendary'};
 for(const [e,f] of [[{type:'hit'},'punch'],[{type:'ko'},'ko'],[{type:'heal'},'heal'],[{type:'shield'},'shield'],[{type:'skill_hit',tactic:'barrage'},'multi'],[{type:'skill_hit',message:'Kamehameha'},'beam'],[{type:'skill_hit',effect:'u:g0:gear'},'slash'],[{type:'critical'},'critical'],[{type:'status',tactic:'slow'},'control']]){
  assert.equal(attackProfile(e,h).family,f);
 }
 assert.equal(attackProfile({type:'skill',effect:'u:g1:foo'},h).weapon,true);
 assert.equal(packColors.length,7);assert.equal(rankOf('divine'),6);
 for(let i=0;i<6;i++)assert.ok(atmosphere(i).includes('env47-'+i));
});
test('Recovered sources never claim identity and rights approval',()=>{
 for(const a of Object.values(RECOVERED_ART)){assert.ok(fs.existsSync(a.path));assert.notEqual(a.canonical_verified,true);assert.ok(a.license);}
});
