import {asset} from '../arena/media.js';
import {horizon,arena,scene} from '../v15/theme.js';
export const MODES=Object.freeze([
 ['solo','SOLO · AVENTURE','Expédition solo','Une équipe, des choix, un gardien par acte.','setup','','recruit','solo'],
 ['draft','SOLO · STRATÉGIE','Draft Budget','Construis la meilleure équipe sous contrainte.','mini','draft','recruit','solo'],
 ['auto5','SOLO · COMBAT','Auto 5','Cinq héros. Un combat automatique.','mini','auto5','arena','solo'],
 ['tournament','SOLO · TOURNOI','Arena Cup','Trois affrontements pour atteindre le sommet.','mini','tournament','gates','solo'],
 ['auction','ENTRE AMIS · ENCHÈRES','Draft Challenge','Mise sur les héros. Surprends tes rivaux.','party','auction','hall','amis'],
 ['cup','ENTRE AMIS · TOURNOI','Coupe multijoueur','Deux à quatre joueurs. Un champion.','party','cup','gates','amis'],
 ['keep','ENTRE AMIS · AUDACE','Garder ou tenter','Garde ce héros, ou parie sur le prochain.','party','keep','event','amis'],
 ['preferences','ENTRE AMIS · DÉFIS','Le duel des goûts','Révèle les vrais favoris de tes amis.','party','preferences','recruit','amis'],
 ['arcade','ARCADE · PARTIES COURTES','Arcade multivers','La collection de défis rapides et inventifs.','arcade','','hall','arcade'],
 ['duel','ARCADE · INSTINCT','Power Duel','Qui l’emporte ? Choisis au bon moment.','mini','duel','arena','arcade'],
 ['rank','ARCADE · PARI','Blind Rank','Classe les combattants sans connaître la suite.','mini','rank','event','arcade'],
 ['pairs','ARCADE · MÉMOIRE','Paires du destin','Retrouve les visages avant la fin du temps.','extra','pairs','recruit','arcade'],
 ['intruder','ARCADE · OBSERVATION','Un visage de trop','Un intrus s’est glissé parmi eux.','extra','intruder','event','arcade'],
 ['relay','ARCADE · MÉMOIRE','Le relais des signes','Retrouve chaque séquence de mémoire.','extra','relay','hall','arcade'],
 ['collection','COLLECTION · SIX UNIVERS','La cartothèque','Explore, retrouve et admire toutes tes cartes.','collection','','horizon','collection'],
 ['pantheon','PANTHÉON · SOUVENIRS','Le Panthéon','Ces équipes ont laissé leur trace.','pantheon','','gates','collection']
]);
export function recruitment(world){return 'assets/v16/'+({DB:'db',HXH:'hxh',NARUTO:'naruto',ONEPIECE:'onepiece',JOJO:'jojo',BERSERK:'berserk'}[world]||'db')+'-recruit.webp';}
export function modeArt(role,world){return role==='recruit'?recruitment(world):role==='hall'?'assets/v16/arcade-hall.webp':role==='gates'?'assets/v16/tournament-gates.webp':role==='arena'?arena(world):role==='horizon'?horizon(world):scene(role,world);}
const specials={solo:'◈',draft:'✧',auto5:'⚔',tournament:'♛',auction:'⚖',cup:'🏆',keep:'✦',preferences:'♡',arcade:'⌘',duel:'✧',rank:'◇',pairs:'♧',intruder:'◉',relay:'⌁',collection:'▤',pantheon:'♛'};
function modeButton([key,sub,title,line,action,id,art,group],world,saves){
 const attrs=action==='extra'?`data-v15-game="open" data-id="${id}"`:`data-a="${action}" ${action==='party'?`data-party-mode="${id}"`:`data-id="${id}"`}`;
 return `<article class="v31-mode v31-mode-${key}" data-v31-category="${group}" data-mode-key="${key}" data-mode-art="${art}" style="--mode-art:url('${asset(artForMode(key,art,world))}')">
 <div class="v31-mode-art" aria-hidden="true"></div><div class="v31-mode-gradient" aria-hidden="true"></div>
 <div class="v31-mode-top"><span>${sub}</span><i>${specials[key]}</i></div>
 <div class="v31-mode-copy"><h3>${title}</h3><p>${line}</p><div class="v31-mode-actions"><button ${attrs} data-world="${world}" class="v31-play" aria-label="Jouer à ${title}">JOUER <span>↗</span></button>${key==='solo'?`<button class="v31-mode-resume" data-a="resume" data-worlds="${(saves[world]||[world]).join(',')}" ${saves[world]?'':'hidden'}>REPRENDRE</button>`:''}</div></div>
 </article>`;
}
const MODE_ART={
 solo:w=>'assets/ultimate/'+({DB:'db',HXH:'hxh',NARUTO:'naruto',ONEPIECE:'onepiece',JOJO:'jojo',BERSERK:'berserk'}[w]||'db')+'-realm.webp',
 draft:()=> 'assets/theme/tile-draft.webp',auto5:()=> 'assets/theme/tile-fight.webp',tournament:()=> 'assets/theme/tile-tournament.webp',
 auction:()=> 'assets/v13/auction.webp',cup:()=> 'assets/v16/tournament-gates.webp',keep:()=> 'assets/v13/lounge.webp',preferences:()=> 'assets/v13/lounge.webp',
 arcade:()=> 'assets/v20/arcade.webp',duel:()=> 'assets/v20/arena.webp',rank:()=> 'assets/v14/maps/act-06-ruines-orages.webp',
 pairs:()=> 'assets/theme/tile-collection.webp',intruder:()=> 'assets/v15/scenes/crossroads.webp',relay:()=> 'assets/v16/arcade-hall.webp',
 collection:()=> 'assets/theme/tile-collection.webp',pantheon:()=> 'assets/v20/archive.webp'
};
export function artForMode(key,role,world){return MODE_ART[key]?.(world)||modeArt(role,world);}
export function modesMarkup(world,saves){return `<section class="v31-mode-hub" id="v31-modes" aria-label="Choisir un mode de jeu">
 <div class="v31-mode-head"><div><span class="v31-label">LE MULTIVERS · TES RÈGLES</span><h2>À CHACUN <em>SON ARÈNE.</em></h2><p>Une aventure au long cours, un duel rapide, un tournoi entre amis : choisis ton expérience.</p></div><div class="v31-mode-count"><strong>16</strong><span>MODES À EXPLORER</span></div></div>
 <div class="v31-filter-row" role="group" aria-label="Filtrer les modes"><button class="v31-filter active" data-v31-filter="all" aria-pressed="true">TOUS</button><button class="v31-filter" data-v31-filter="solo" aria-pressed="false">SOLO</button><button class="v31-filter" data-v31-filter="amis" aria-pressed="false">ENTRE AMIS</button><button class="v31-filter" data-v31-filter="arcade" aria-pressed="false">ARCADE</button><button class="v31-filter" data-v31-filter="collection" aria-pressed="false">COLLECTION</button></div>
 <div class="v31-mode-grid">${MODES.map(m=>modeButton(m,world,saves)).join('')}</div><div class="v31-mode-footer"><span>SEIZE EXPÉRIENCES · SIX UNIVERS · UN SEUL JEU</span><span>KI ARENA — V31</span></div>
 </section>`;}
export function paintModes(world){document.querySelectorAll('.v31-mode').forEach(el=>{el.style.setProperty('--mode-art',`url('${asset(artForMode(el.dataset.modeKey,el.dataset.modeArt,world))}')`);el.querySelectorAll('[data-world]').forEach(btn=>btn.dataset.world=world);});}
let cleanup=()=>{};
export function mountModes(root){cleanup();const zone=root.querySelector('.v31-mode-hub');if(!zone)return;
 const onClick=e=>{const f=e.target.closest('[data-v31-filter]');if(!f)return;const category=f.dataset.v31Filter;zone.querySelectorAll('.v31-filter').forEach(b=>{const on=b===f;b.classList.toggle('active',on);b.setAttribute('aria-pressed',String(on));});zone.querySelectorAll('.v31-mode').forEach(card=>{card.hidden=category!=='all'&&card.dataset.v31Category!==category;});};
 zone.addEventListener('click',onClick);cleanup=()=>zone.removeEventListener('click',onClick);
}
