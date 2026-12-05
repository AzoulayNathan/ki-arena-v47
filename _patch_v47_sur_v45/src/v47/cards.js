// Cinema 07: one fixed reading grid; rarity changes material, image depth and typography.
export const RANKS=['common','uncommon','rare','super_rare','epic','legendary','divine'];
export const LABELS=['Commune','Peu commune','Rare','Super rare','Épique','Légendaire','Divine'];
export const escape=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const glyphs={atk:'M4 20 20 4l1 5L10 20M3 15l6 6',hp:'M12 21S1 15 2 8c1-7 9-5 10 0 1-5 9-7 10 0 1 7-10 13-10 13',vit:'M14 2 5 14h6l-1 8 9-13h-6Z',guard:'M12 2 21 6v7c-1 6-9 10-9 10S4 19 3 13V6Z',heal:'M12 3v18M3 12h18',control:'M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20M12 7v5l4 2',multi:'M3 7h15m-4-4 4 4-4 4M21 17H6m4-4-4 4 4 4',star:'m12 2 3 7 7 3-7 3-3 7-3-7-7-3 7-3Z'};
const icon=(k)=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${glyphs[k]||glyphs.star}"/></svg>`;
export function effectKind(e={}){const v=(e.op||e.type||'').toLowerCase();return /ward|cover|bastion|shield|guard|barrier/.test(v)?'guard':/heal|mend|aid|regen|purify|cleanse|revive|leech/.test(v)?'heal':/haste|speed|accel/.test(v)?'vit':/slow|silence|stun|mark|weaken|time|control/.test(v)?'control':/echo|barrage|multi|clone|chain|extra|splash/.test(v)?'multi':/pierce|shatter|bleed|sever|counter|retaliate|hit|critical|atk/.test(v)?'atk':'star'}
export function cinemaCard(h,{finish='black',unit=null,art='',effects=[],compact=false}={}){
 const rank=Math.max(0,RANKS.indexOf(h.rarity7||h.rarity)),f=finish==='gold'?'gold':finish==='white'?'white':'black',gear=!!(h.category||h.params),mul=f==='gold'?1.1:1;
 const b=h.baseBoosts||{},bm=f==='gold'?1.12:f==='white'?1.04:1;
 const boost=k=>b[k]?`+${Math.round(b[k]*bm)}%`:'—';
 const vals=gear?[boost('atk'),boost('hp'),boost('speed')]:[unit?.attack??Math.round((h.attack||0)*mul),unit?.hp??Math.round((h.maxHp||0)*mul),unit?.speed??Math.round((h.speed||0)*mul)];
 const stat=(k,v,label)=>`<span class="cin47-stat s-${k}" title="${label}"><i>${icon(k)}</i><b data-stat="${k}">${escape(v)}</b></span>`;
 const sub=gear?'':h.form&& !/^(base|source)$/i.test(h.form)?h.form:'';
 const fx=effects.map(e=>`<span class="cin47-effect e-${effectKind(e)}" title="${escape(e.name+': '+(e.description||''))}">${icon(effectKind(e))}</span>`).join('');
 return `<span class="cin47 rank-${rank+1} material-${f} ${gear?'object':''} ${compact?'small-face':''}" role="img" aria-label="${escape(h.name)}, ${LABELS[rank]}, ${f==='gold'?'spéciale':f==='white'?'blanche':'noire'}"><span class="cin47-art">${art?`<img src="${escape(art)}" alt="${escape(h.name)}" decoding="async" ${compact?'loading="eager"':'loading="lazy"'} onerror="this.hidden=true;this.parentElement.classList.add('art-error')">`:''}<span class="cin47-missing">Illustration indisponible</span></span><span class="cin47-fade"></span><span class="cin47-border"></span><span class="cin47-rank" title="${LABELS[rank]}"><i></i>${['I','II','III','IV','V','VI','VII'][rank]}</span><span class="cin47-name"><strong>${escape(h.name)}</strong><small>${escape(sub)}</small></span><span class="cin47-stats">${stat('atk',vals[0],'Attaque')}${stat('hp',vals[1],'Points de vie')}${stat('vit',vals[2],'Vitesse')}</span><span class="cin47-effects">${fx}</span><span class="cin47-sheen"></span></span>`;
}
