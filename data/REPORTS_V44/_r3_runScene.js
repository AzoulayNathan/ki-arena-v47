runScene=r=>Number.isInteger(r.act)?'assets/v33/solo/acts/'+CHAPTER_ART[r.act%6]+'.webp':bg(r.worlds[0]);
const worldSlug=w=>({DB:'db',ONEPIECE:'onepiece',NARUTO:'naruto',HXH:'hxh',JOJO:'jojo',BERSERK:'berserk'})[w];
const heroIds={DB:'DB:db-goku-ultra-instinct-maitrise',HXH:'HXH:hxh-killua-zoldyck-godspeed-kanmuru',NARUTO:'NARUTO:naruto-naruto-uzumaki-mode-ermite',ONEPIECE:'ONEPIECE:onepiece-monkey-d-luffy-gear-5-nika',JOJO:'JOJO:jojo-jotaro-kujo-star-platinum-the-world',BERSERK:'BERSERK:berserk-guts-armure-du-berserker-rage'};
function hero(w){const h=ALL.byId.get(heroIds[w])||[...ALL.heroes