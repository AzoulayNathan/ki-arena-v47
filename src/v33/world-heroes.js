/* Curated, validated display cards: each ID exists in the V32 gameplay catalog. */
export const WORLD_HEROES={
 DB:{id:'DB:db-goku-adulte-kaioken',name:'Goku',form:'Kaioken',portrait:'assets/v27/portraits/goku-kaioken.webp'},
 HXH:{id:'HXH:hxh-killua-zoldyck-godspeed-kanmuru',name:'Killua',form:'Godspeed',portrait:'assets/v28/portraits/killua-godspeed.webp'},
 NARUTO:{id:'NARUTO:naruto-naruto-uzumaki-shippuden-base',name:'Naruto',form:'Shippuden',portrait:'assets/v31/corrected/naruto-naruto-uzumaki-shippuden-base.webp'},
 ONEPIECE:{id:'ONEPIECE:onepiece-monkey-d-luffy-gear-5-nika',name:'Luffy',form:'Gear 5',portrait:'assets/v27/portraits/luffy-gear5.webp'},
 JOJO:{id:'JOJO:jojo-jotaro-kujo-star-platinum-partie-3',name:'Jotaro',form:'Star Platinum',portrait:'assets/v27/portraits/jotaro-star-platinum.webp'},
 BERSERK:{id:'BERSERK:berserk-guts-guerrier-noir-dragon-slayer',name:'Guts',form:'Black Swordsman',portrait:'assets/v27/portraits/guts-black-swordsman.webp'}
};
export const WORLD_LANDSCAPES={
 DB:'assets/v33/univers/fonds/DB_fond.webp',
 HXH:'assets/v33/univers/fonds/HXH_fond.webp',
 NARUTO:'assets/v33/univers/fonds/NARUTO_fond.webp',
 ONEPIECE:'assets/v33/univers/fonds/ONEPIECE_fond.webp',
 JOJO:'assets/v33/univers/fonds/JOJO_fond.webp',
 BERSERK:'assets/v33/univers/fonds/BERSERK_fond.webp'
};
export function heroForWorld(world){return WORLD_HEROES[world]||WORLD_HEROES.DB;}
