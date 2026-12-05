import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
import {registry25,WORLDS25} from '../src/v25/catalog.js';
import {RELICS25} from '../src/v25/relics.js';
import {equipmentEffects28,V28_KEYWORDS} from '../src/v28/effects.js';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),out=path.join(root,'data','CATALOGUE_V28');fs.mkdirSync(out,{recursive:true});
const labels={DB:'Dragon_Ball',HXH:'Hunter_x_Hunter',NARUTO:'Naruto',ONEPIECE:'One_Piece',JOJO:'JoJo_1_a_6',BERSERK:'Berserk'};
const display={personnage:'PERSONNAGES',arme:'ARMES',armure:'ARMURES',outil:'OUTILS',bonus:'BONUS',relique:'RELIQUES'};
const escape=x=>{if(x==null)return '';const s=typeof x==='string'?x:typeof x==='object'?JSON.stringify(x):String(x);return '"'+s.replaceAll('"','""')+'"';};
function csv(p,rows,header){fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,'\uFEFF'+[header.map(escape).join(';'),...rows.map(x=>header.map(h=>escape(x[h])).join(';'))].join('\n')+'\n','utf8');}
const header=['id','univers','categorie','nom','forme','rarete','atq','pv','vitesse','total_stats','power_anchor','nb_effets','mots_cles','identite_canon','type_fruit','proprietaire_fruit','visuel','statut_visuel'];
for(let i=1;i<=5;i++)header.push(`effet_${i}_nom`,`effet_${i}_mot_cle`,`effet_${i}_declencheur`,`effet_${i}_description`);
const all=[],audit=[];const index={};
const makeRow=(card,category)=>{
 const universe=card.universe,source=card.sourceId||String(card.id).split(':').pop();
 let image=card.portrait||card.image||card.asset||'',status='A_VERIFIER';
 if(!image&&category!=='relique'){
  const p='assets/equipment/'+({DB:'db',HXH:'hxh',NARUTO:'naruto',ONEPIECE:'onepiece',JOJO:'jojo',BERSERK:'berserk'}[universe])+'/'+source+'.webp';
  if(fs.existsSync(path.join(root,p)))image=p;
 }
 if(image.startsWith('assets/v28/'))status='ILLUSTRATION_ORIGINALE_V28';
 else if(image.startsWith('assets/v27/'))status='ILLUSTRATION_ORIGINALE_V27';
 else if(image&&fs.existsSync(path.join(root,image)))status='FICHIER_PRESENT_CANON_NON_VERIFIE';
 else if(image)status='CHEMIN_MANQUANT';
 else status='VISUEL_MANQUANT';
 const e=card.effects||[],row={id:card.id,univers:universe,categorie:category,nom:card.name,forme:card.form||'',rarete:card.rarity||'common',atq:card.attack??'',pv:card.maxHp??'',vitesse:card.speed??'',total_stats:card.total??card.powerScore??'',power_anchor:card.powerAnchor28??'',nb_effets:e.length,mots_cles:e.map(x=>x.op||x.type).join(' / '),identite_canon:card.canonStatus||card.gameplayOrigin||'HERITAGE_V25_A_VERIFIER',type_fruit:card.fruitType||'',proprietaire_fruit:card.fruitOwner||'',visuel:image,statut_visuel:status};
 for(let i=0;i<5;i++){const x=e[i]||{};row[`effet_${i+1}_nom`]=x.name||'';row[`effet_${i+1}_mot_cle`]=x.op||x.type||'';row[`effet_${i+1}_declencheur`]=x.trigger||'';row[`effet_${i+1}_description`]=x.description||'';}
 audit.push({id:row.id,univers:universe,categorie:category,nom:row.nom,forme:row.form,visuel:image,statut_visuel:status,priorite:status==='VISUEL_MANQUANT'||status==='CHEMIN_MANQUANT'?'P0':status==='FICHIER_PRESENT_CANON_NON_VERIFIE'?'P1':'OK'});
 return row;
};
for(const universe of WORLDS25){
 const reg=registry25([universe]);const group={personnage:reg.heroes.map(x=>makeRow(x,'personnage'))};
 for(const cat of ['arme','armure','outil','consommable'])group[cat==='consommable'?'bonus':cat]=reg.items.filter(x=>x.category===cat).map(x=>makeRow(x,cat==='consommable'?'bonus':cat));
 const rs=RELICS25.filter(x=>x.universe===universe).map(x=>({...x,category:'relique',effects:[{name:x.params?.name||x.name,op:x.params?.op||x.type,trigger:x.params?.trigger||'opening',description:x.params?.description||x.text},...equipmentEffects28({...x,category:'outil'}).slice(1)]}));
 group.relique=rs.map(x=>makeRow(x,'relique'));
 const counts={};for(const [cat,entries] of Object.entries(group)){
  const filename=path.join(out,labels[universe],display[cat]+'.csv');csv(filename,entries,header);
  all.push(...entries);counts[cat]=entries.length;
 }
 index[universe]=counts;
}
csv(path.join(out,'TOUTES_LES_CARTES_V28.csv'),all,header);
csv(path.join(out,'AUDIT_VISUELS.csv'),audit,['id','univers','categorie','nom','forme','visuel','statut_visuel','priorite']);
csv(path.join(out,'MOTS_CLES_V28.csv'),V28_KEYWORDS.map(x=>({...x})),['id','name','description','trigger']);
fs.writeFileSync(path.join(out,'INDEX.json'),JSON.stringify({version:'28.0.0',total:all.length,heroes:all.filter(x=>x.categorie==='personnage').length,items:all.filter(x=>!['personnage','relique'].includes(x.categorie)).length,relics:all.filter(x=>x.categorie==='relique').length,universes:index},null,2));
console.log(JSON.stringify({all:all.length,heroes:all.filter(x=>x.categorie==='personnage').length,items:all.filter(x=>!['personnage','relique'].includes(x.categorie)).length,relics:all.filter(x=>x.categorie==='relique').length,images:statusCount()},null,2));
function statusCount(){const o={};for(const r of audit)o[r.statut_visuel]=(o[r.statut_visuel]||0)+1;return o;}
