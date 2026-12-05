// Royal Cinema: live scene derived solely from the saved graph, never a painted route.
export const NODE_NAMES={normal:'Combat',elite:'Élite',boss:'Boss',rest:'Repos',shop:'Marchand',event:'Rencontre',treasure:'Trésor'};
const ICONS={normal:'atk',elite:'elite',boss:'boss',rest:'flame',shop:'shop',event:'event',treasure:'treasure'};
const COLORS={normal:'#ef6256',elite:'#c18aff',boss:'#ff5265',rest:'#6cd99b',shop:'#eac170',event:'#7ad8ed',treasure:'#f0c868'};
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export const actBackground=act=>`assets/v48/maps/act-${String(Math.min(10,Math.max(1,(Number(act)||0)+1))).padStart(2,'0')}.webp`;
export const connected=(n,t)=>t.row===n.row+1&&(Math.abs(n.lane-t.lane)<=1||t.kind==='boss');
export function normalizedRows(run){
 // Legacy saves may contain three first fights. Preserve the chosen one if already entered.
 const chosen=(run.trail||[]).find(id=>run.map[0].some(n=>n.id===id));
 return run.map.map((row,i)=>i===0?[row.find(n=>n.id===chosen)||row.find(n=>n.lane===1)||row[0]]:row);
}
export function mapModel(run,allowedIds=[],overview=false){
 const rows=normalizedRows(run),all=rows.flat(),byId=new Map(all.map(n=>[n.id,n]));
 const trail=(run.trail||[]).filter(id=>byId.has(id)),visited=new Set(trail),current=byId.get(trail.at(-1))||rows[0][0];
 const allowed=new Set(allowedIds.filter(id=>byId.has(id))),last=rows.length-1,step=Math.min(last,Math.max(0,run.step||0)),boss=rows[last][0];
 const focusStart=Math.max(0,current.row-1),focusEnd=Math.min(last,Math.max(2,step+1));
 const visible=all.filter(n=>overview||(n.row>=focusStart&&n.row<=focusEnd&&(n.row!==current.row||n.id===current.id)&&(n.row>=current.row||visited.has(n.id)))||n.id===current.id||n.id===boss.id);
 const positions=new Map(),near=step>=7;
 for(const n of visible){
  let x,y,s;
  if(overview){const t=n.row/last;x=150+1270*t+(n.lane-1)*15;y=730-545*t+(n.lane-1)*(95-30*t);s= n.kind==='boss'?65:42;}
  else if(n.kind==='boss'){x=near?1300:1430;y=near?245:152;s=near?94:64;}
  else {const rel=n.row-current.row, slots=step===0?0:rel; x=step===0?300+n.row*320:430+slots*300; y=step===0?680-n.row*140:620-slots*130; if(n.row===current.row&&n.id===current.id){x=step===0?300:430;y=step===0?680:620;}else{y+=(n.lane-1)*126;x+=(n.lane-1)*34;} s=n.id===current.id?78:allowed.has(n.id)?72:50; if(rel<0){x=145;y=735+(n.lane-1)*45;s=42;}}
  positions.set(n.id,{x,y,s});
 }
 const edges=[];for(let i=0;i<rows.length-1;i++)for(const n of rows[i])for(const t of rows[i+1])if(connected(n,t)&&positions.has(n.id)&&positions.has(t.id)){
  const pathIndex=trail.indexOf(n.id),status=pathIndex>=0&&trail[pathIndex+1]===t.id?'past':n.id===current.id&&allowed.has(t.id)?'open':'future';
  edges.push({from:n.id,to:t.id,status});
 }
 return {visible,positions,edges,current,allowed,visited,step,boss,near,trail};
}
function stage(run,ids,overview){
 const m=mapModel(run,ids,overview),kind=n=>NODE_NAMES[n.kind]||n.kind;
 const edge=m.edges.map(e=>{const a=m.positions.get(e.from),b=m.positions.get(e.to),mx=(a.x+b.x)/2;return `<path class="route48 ${e.status}" d="M${a.x} ${a.y} C${mx} ${a.y},${mx} ${b.y},${b.x} ${b.y}"/>`}).join('');
 const markers=m.visible.map(n=>{const p=m.positions.get(n.id),open=m.allowed.has(n.id),seen=m.visited.has(n.id),cur=n.id===m.current.id,kindName=kind(n),isBoss=n.kind==='boss';const cl=`map48-node ${open?'open':''} ${seen?'seen':''} ${cur?'current':''} ${isBoss?'boss':''} ${isBoss&&m.near?'approach':''}`;
  const inner=`<span class="map48-medal"><img src="assets/v48/icons/${ICONS[n.kind]||'event'}.svg" alt="">${seen?'<img class="map48-check" src="assets/v48/icons/check.svg" alt="">':''}</span><span class="map48-node-name">${cur?(seen?'POSITION ACTUELLE':'DÉPART'):'<small>'+String(n.row+1).padStart(2,'0')+'</small>'}${cur?'': ' · '+esc(kindName)}</span>`;
  const at=`class="${cl}" style="--x:${p.x/16}%;--y:${p.y/9}%;--s:${p.s/16}%;--node:${COLORS[n.kind]||'#e4bd7d'}" title="Étape ${n.row+1} : ${esc(kindName)}${seen?' — visitée':''}"`;
  return open?`<button ${at} data-action="node" data-id="${esc(n.id)}" aria-label="Choisir ${esc(kindName)}, étape ${n.row+1}">${inner}</button>`:`<div ${at} aria-label="${esc(kindName)} ${seen?'visitée':'future'}, étape ${n.row+1}">${inner}</div>`;
 }).join('');
 return `<section class="map48-scene ${overview?'overview':'focus'} ${m.near?'near-boss':''}"  aria-label="${overview?'Carte complète':'Progression actuelle'}"><div class="map48-land" style="background-image:linear-gradient(0deg,#08101c70,transparent 38%,#10102115),url('${actBackground(run.act)}')"></div><div class="map48-fortress"></div><div class="map48-mist"></div><svg class="map48-routes" viewBox="0 0 1600 900" preserveAspectRatio="none" aria-hidden="true">${edge}</svg>${markers}<span class="map48-corner">ACTE ${run.act+1} ${run.act>=9?' · ∞':''}<small>ÉTAPE ${m.step+1}/${run.map.length}</small></span><span class="map48-boss-title">${m.near?'Le gardien approche':'Gardien de l’acte'}</span></section>`;
}
export function mapMarkup48(run,allowedIds=[]){
 return `<div class="royal-map48"><input type="radio" name="map48-view" id="map48-focus" checked><input type="radio" name="map48-view" id="map48-overview"><div class="map48-switch"><label for="map48-focus">Position actuelle</label><label for="map48-overview">Parcours complet</label><span>Historique visuel · aucun retour en combat</span></div><div class="map48-views">${stage(run,allowedIds,false)}${stage(run,allowedIds,true)}</div><div class="map48-key"><span><i style="--c:#edbd6c"></i> Parcouru</span><span><i style="--c:#f9e3b2"></i> Accessible</span><span><i style="--c:#9698ab"></i> À venir</span><span><i style="--c:#ff5265"></i> Boss</span></div></div>`;
}
