import {listMemories,scoreMemory} from '../v20/pantheon-storage.js';

/** Meilleur acte atteint pour un monde (bosses vaincus ≈ actes franchis). */
export function worldRecord(world,storage=globalThis.localStorage){
 const list=listMemories(storage).filter(m=>(m.worlds||[]).includes(world)&&!m.incomplete);
 if(!list.length)return null;
 list.sort((a,b)=>{const A=scoreMemory(a),B=scoreMemory(b);for(let i=0;i<A.length;i++){if(A[i]!==B[i])return B[i]-A[i];}return 0;});
 const best=list[0];
 const act=Math.max(best.act|0,best.bosses|0);
 return {act,bosses:best.bosses|0,depth:best.depth|0,wins:best.wins|0,outcome:best.outcome||'',runId:best.runId,max:act};
}

export function recordChipMarkup(world){
 const rec=worldRecord(world),act=rec?.act||0;
 const flames='<span class="v23-flames" aria-hidden="true"><i></i><i></i><i></i></span>';
 return `<div class="v23-record-chip ${act?'':'is-empty'}" data-v23-record="${world}" role="status" title="Meilleur acte atteint">${flames}<span class="v23-record-label">Meilleur acte</span><b class="v23-record-num">${act||'—'}</b></div>`;
}

export function paintWorldRecord(world){
 const host=document.querySelector(`[data-v23-record="${world}"]`)||document.querySelector('[data-v23-record]');
 if(!host)return;
 host.outerHTML=recordChipMarkup(world);
}
