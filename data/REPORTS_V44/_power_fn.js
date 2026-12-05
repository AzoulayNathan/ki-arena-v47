power=h=>(h.attack||0)+(h.maxHp||0)+(h.speed||0);
export function unique(r,pool,n){const seen=new Set();return shuffle(r,pool).filter(x=>!seen.has(x.person||x.id)&&seen.add(x.person||x.id)).slice(0,n);}
export function createRun(worlds,{seed,mode='adventure'}={}){const c=catalog(worlds);const r={schema:40,id:uid(),seed:seed||uid(),seeded:!!seed,draws:0,worlds:c.worlds,phase:'draft',act:0,step:0,la