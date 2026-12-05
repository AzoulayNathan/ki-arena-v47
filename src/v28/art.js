/** Original, stylistic fan illustrations. Overrides EXACT characters + forms only. */
const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
const art=[
 ['ONEPIECE',/^trafalgar d water law$/,/eveil|kroom/,'law-kroom'],
 ['ONEPIECE',/^eustass kid$/,/eveil|assign/,'kid-assign'],
 ['ONEPIECE',/^nami$/,/zeus/,'nami-zeus'],
 ['JOJO',/^giorno giovanna$/,/gold experience requiem/,'giorno-ger'],
 ['JOJO',/^enrico pucci$/,/c moon/,'pucci-cmoon'],
 ['JOJO',/^diavolo$/,/king crimson/,'diavolo-kingcrimson'],
 ['HXH',/^killua zoldyck$/,/godspeed|kanmuru/,'killua-godspeed'],
 ['NARUTO',/^sasuke uchiha$/,/rinnegan/,'sasuke-rinnegan'],
 ['DB',/^vegeta$/,/ultra ego/,'vegeta-ultra-ego']
];
export function art28(c){const name=norm(c?.name),form=norm(c?.form);for(const [w,n,f,slug] of art)if(c.universe===w&&n.test(name)&&f.test(form))return `assets/v28/portraits/${slug}.webp`;return null;}
export const ART_OVERRIDES_28=art.length;
