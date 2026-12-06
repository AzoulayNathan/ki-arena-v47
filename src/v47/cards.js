import {normalizeFinish,finishMultiplier,gearMultiplier,EDITION_LABEL} from '../v51/editions.js';
// Cinema 51: one fixed reading grid; rarity changes material, image depth and typography.
export const RANKS=['common','uncommon','rare','super_rare','epic','legendary','divine'];
export const LABELS=['Commune','Peu commune','Rare','Super rare','Épique','Légendaire','Divine'];
export const escape=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const glyphs={atk:'M4 20 20 4l1 5L10 20M3 15l6 6',hp:'M12 21S1 15 2 8c1-7 9-5 10 0 1-5 9-7 10 0 1 7-10 13-10 13',vit:'M14 2 5 14h6l-1 8 9-13h-6Z',guard:'M12 2 21 6v7c-1 6-9 10-9 10S4 19 3 13V6Z',heal:'M12 3v18M3 12h18',control:'M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20M12 7v5l4 2',multi:'M3 7h15m-4-4 4 4-4 4M21 17H6m4-4-4 4 4 4',star:'m12 2 3 7 7 3-7 3-3 7-3-7-7-3 7-3Z'};
const icon=k=>`<img class="royal48-icon" src="assets/v48/icons/${k}.svg" alt="" aria-hidden="true">`;
const spell=e=>{const v=[e.visual,e.name,e.op,e.type].join(' ').toLowerCase();return /kamehameha|rayon|beam|canon|laser/.test(v)?'beam':/foudre|éclair|lightning|thunder/.test(v)?'lightning':/glace|givre|frost|ice/.test(v)?'frost':/flamme|feu|burn|ember|fire/.test(v)?'flame':/poison|toxine/.test(v)?'poison':/vortex|tourbillon|orbit/.test(v)?'vortex':/slash|lame|tranch|sever|bleed|pierce/.test(v)?'slash':({guard:'guard',heal:'heal',vit:'lightning',control:'control',multi:'multi',atk:'slash',star:'aura'}[effectKind(e)]||'aura')};
export function effectKind(e={}){const v=(e.op||e.type||'').toLowerCase();return /ward|cover|bastion|shield|guard|barrier/.test(v)?'guard':/heal|mend|aid|regen|purify|cleanse|revive|leech/.test(v)?'heal':/haste|speed|accel/.test(v)?'vit':/slow|silence|stun|mark|weaken|time|control/.test(v)?'control':/echo|barrage|multi|clone|chain|extra|splash/.test(v)?'multi':/pierce|shatter|bleed|sever|counter|retaliate|hit|critical|atk/.test(v)?'atk':'star'}
export function cinemaCard(h,{finish='black',unit=null,art='',effects=[],compact=false,era='v51'}={}){
 const rank=Math.max(0,RANKS.indexOf(h.rarity7||h.rarity)),f=normalizeFinish(finish),gear=!!(h.category||h.params),mul=finishMultiplier(f);
 const eraNorm=era==='v47'||era==='v48'?era:'v51';
 const framePack=eraNorm==='v51'?'v51':'v48';
 const frameF=(framePack==='v48'&&(f==='ultimate'||f==='infinite'))?'gold':f;
 const eraClass=eraNorm==='v51'?'cin47 royal48 cinema51':eraNorm==='v48'?'cin47 royal48 era48':'cin47 era47';
 const iconPack=eraNorm==='v51'?'v51':'v48';
 const b=h.baseBoosts||{},bm=gearMultiplier(f);
 const boost=k=>b[k]?`+${Math.round(b[k]*bm)}%`:'—';
 const vals=gear?[boost('atk'),boost('hp'),boost('speed')]:[unit?.attack??Math.round((h.attack||0)*mul),unit?.hp??Math.round((h.maxHp||0)*mul),unit?.speed??Math.round((h.speed||0)*mul)];
 const stat=(k,v,label)=>`<span class="cin47-stat s-${k}" title="${label}"><i><img src="assets/${iconPack}/icons/${k}.svg" alt="" aria-hidden="true"></i><b data-stat="${k}">${escape(v)}</b></span>`;
 const UNI={DB:'Dragon Ball',ONEPIECE:'One Piece',NARUTO:'Naruto',HXH:'Hunter × Hunter',JOJO:'JoJo',BERSERK:'Berserk'};
 const CAT={arme:'Arme',armure:'Armure',outil:'Outil',consommable:'Consommable'};
 const form=h.form&&!/^(base|source)$/i.test(String(h.form))?String(h.form):'';
 const formOk=form&&!String(h.name||'').toLowerCase().includes(form.toLowerCase());
 const sub=gear?(CAT[h.category]||(h.params||h.category==='relique'?'Relique':'')):(formOk?form:(UNI[h.universe]||h.universe||''));
 const fx=effects.map(e=>`<span class="cin47-effect e-${effectKind(e)}" title="${escape((e.name||e.op||e.type||'Capacité')+': '+(e.description||''))}">${icon(spell(e))}</span>`).join('');
 const edition=eraNorm==='v51'?`<span class="cin51-edition" title="${LABELS[rank]} · ${EDITION_LABEL[f]}">${f==='infinite'?'∞':f==='ultimate'?'✦':f==='gold'?'♛':''}</span>`:'';
 const artImg=art?`<img src="${escape(art)}" alt="${escape(h.name)}" decoding="async" ${compact?'loading="eager"':'loading="lazy"'} onerror="this.hidden=true;this.parentElement.classList.add('art-error')">`:'';
 return `<span class="${eraClass} rank-${rank+1} material-${f} ${gear?'object':''} ${compact?'small-face':''} ${art?'':'no-art'}" role="img" aria-label="${escape(h.name)}, ${LABELS[rank]}, ${EDITION_LABEL[f]}"><span class="cin47-art">${artImg}<span class="cin47-missing">Illustration indisponible</span></span><span class="cin47-fade"></span><img class="royal48-frame" src="assets/${framePack}/frames/${RANKS[rank]}-${frameF}.svg" alt="" aria-hidden="true">${edition}<span class="cin47-name"><strong class="${String(h.name).length>27?'verylong51':String(h.name).length>17?'long51':''}" title="${escape(h.name)}">${escape(h.name)}</strong><small>${escape(sub||'—')}</small></span><span class="cin47-stats">${stat('atk',vals[0],'Attaque')}${stat('hp',vals[1],'Points de vie')}${stat('vit',vals[2],'Vitesse')}</span><span class="cin47-effects">${fx}</span><span class="cin47-sheen"></span></span>`;
}
