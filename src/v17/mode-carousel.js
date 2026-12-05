import {asset} from '../arena/media.js';
import {horizon,arena,scene} from '../v15/theme.js';
// Titles are genuine, wired game modes: no invented buttons or fake game types.
export const MODES=Object.freeze([
 ['solo','SOLO','Aventure Solo','Équipe et expédition.','setup','','recruit','solo'],
 ['draft','SOLO','Draft Budget','Choisis sous contrainte.','mini','draft','recruit','solo'],
 ['auto5','SOLO','Auto 5','Combat automatique.','mini','auto5','arena','solo'],
 ['tournament','SOLO','Arena Cup','Trois combats.','mini','tournament','gates','solo'],
 ['auction','MULTI','Enchères','Mise sur les héros.','party','auction','hall','amis'],
 ['cup','MULTI','Coupe multijoueur','Un seul champion.','party','cup','gates','amis'],
 ['collection','COLLECTION','Collection','Cartes et inventaire.','collection','','horizon','collection'],
 ['duel','ARCADE','Power Duel','Devine le vainqueur.','mini','duel','arena','arcade'],
 ['keep','MULTI','Garder ou tenter','Un choix risqué.','party','keep','event','amis'],
 ['preferences','MULTI','Préférences','Le duel des goûts.','party','preferences','recruit','amis'],
 ['arcade','ARCADE','Arcade','Défis rapides.','arcade','','hall','arcade'],
 ['rank','ARCADE','Blind Rank','Classe sans connaître la suite.','mini','rank','event','arcade'],
 ['pairs','ARCADE','Paires du destin','Défi de mémoire.','extra','pairs','recruit','arcade'],
 ['intruder','ARCADE','Un visage de trop','Trouve l’intrus.','extra','intruder','event','arcade'],
 ['relay','ARCADE','Relais des signes','Retrouve la séquence.','extra','relay','hall','arcade'],
 ['pantheon','COLLECTION','Panthéon','Les meilleures équipes.','pantheon','','gates','collection']
]);
export const recruitment=world=>'assets/v33/draft/'+(world==='DB'||world==='HXH'||world==='NARUTO'||world==='ONEPIECE'||world==='JOJO'||world==='BERSERK'?world:'DB')+'_recrutement.webp';
export function modeArt(role,world){return role==='recruit'?recruitment(world):role==='hall'?'assets/v16/arcade-hall.webp':role==='gates'?'assets/v16/tournament-gates.webp':role==='arena'?arena(world):role==='horizon'?horizon(world):scene(role,world);}
const ART={
 solo:w=>`assets/v33/univers/fonds/${w||'DB'}_fond.webp`,draft:()=> 'assets/v33/modes/mini/BLIND_RANK_art.webp',auto5:()=> 'assets/v33/modes/mini/DUEL_art.webp',tournament:()=> 'assets/v16/tournament-gates.webp',auction:()=> 'assets/v13/auction.webp',cup:()=> 'assets/v33/solo/acts/act-05-citadelle-celeste.webp',collection:()=> 'assets/v20/archive.webp',duel:()=> 'assets/v33/modes/mini/DUEL_art.webp',keep:()=> 'assets/v33/modes/mini/INTRUS_art.webp',preferences:()=> 'assets/v33/modes/mini/RELAIS_art.webp',arcade:()=> 'assets/v20/arcade.webp',rank:()=> 'assets/v33/modes/mini/BLIND_RANK_art.webp',pairs:()=> 'assets/v33/modes/mini/MEMOIRE_art.webp',intruder:()=> 'assets/v33/modes/mini/INTRUS_art.webp',relay:()=> 'assets/v33/modes/mini/RELAIS_art.webp',pantheon:()=> 'assets/v20/archive.webp'
};
export function artForMode(key,role,world){return ART[key]?.(world)||modeArt(role,world);}
const SYMBOL={solo:'♧',draft:'◇',auto5:'⚔',tournament:'♕',auction:'⚒',cup:'♕',collection:'▤',duel:'⚔',keep:'✦',preferences:'♡',arcade:'✶',rank:'⇅',pairs:'♧',intruder:'◉',relay:'⌁',pantheon:'♕'};
function card([key,cat,title,desc,action,id,art,group],w,saves,i){
 const attrs=action==='extra'?`data-v15-game="open" data-id="${id}"`:`data-a="${action}" ${action==='party'?`data-party-mode="${id}"`:`data-id="${id}"`}`;
 return `<article class="v31-mode v36-mode" data-v31-category="${group}" data-mode-key="${key}" data-mode-art="${art}" data-v36-index="${i}" style="--mode-art:url('${asset(artForMode(key,art,w))}')">
 <div class="v31-mode-art" aria-hidden="true"></div><div class="v31-mode-gradient" aria-hidden="true"></div>
 <div class="v36-mode-content"><div class="v36-mode-symbol">${SYMBOL[key]||'✦'}</div><h3>${title}</h3><span>${desc}</span><div class="v36-mode-actions"><button class="v31-play" ${attrs} data-world="${w}">Jouer <span>↗</span></button>${key==='solo'?`<button class="v31-mode-resume" data-a="resume" data-worlds="${(saves[w]||[w]).join(',')}" ${saves[w]?'':'hidden'}>Reprendre</button>`:''}</div></div></article>`;
}
export function modesMarkup(w,saves){return `<section class="v31-mode-hub v36-mode-hub" id="v36-modes" aria-label="Choix des modes"><div class="v36-mode-head"><div><small>KI ARENA</small><h2>Choix des modes</h2></div><div class="v36-mode-filters v31-filter-row" role="group" aria-label="Filtrer les modes">${[['all','Tous'],['solo','Solo'],['amis','Multi'],['arcade','Arcade'],['collection','Collection']].map(([key,label])=>`<button class="v31-filter ${key==='all'?'active':''}" data-v31-filter="${key}" aria-pressed="${key==='all'}">${label}</button>`).join('')}</div></div>
 <div class="v31-mode-grid v36-mode-grid">${MODES.map((m,i)=>card(m,w,saves,i)).join('')}</div><button class="v36-show-modes" data-v36-more aria-expanded="false">Afficher tous les modes <span>↓</span></button>
 <div class="v36-mode-footer">16 modes · 6 univers · <a href="./expedition/index.html">Exploration 2.5D ↗</a></div></section>`;}
export function paintModes(w){document.querySelectorAll('.v36-mode').forEach(el=>{el.style.setProperty('--mode-art',`url('${asset(artForMode(el.dataset.modeKey,el.dataset.modeArt,w))}')`);el.querySelectorAll('[data-world]').forEach(x=>x.dataset.world=w);});}
let cleanup=()=>{};
export function mountModes(root){cleanup();const zone=root.querySelector('.v36-mode-hub');if(!zone)return;let category='all',expanded=false;
 const update=()=>{const cards=[...zone.querySelectorAll('.v36-mode')];let count=0;cards.forEach(card=>{const match=category==='all'||card.dataset.v31Category===category;if(match)count++;card.hidden=!match||(!expanded&&count>8);});const more=zone.querySelector('[data-v36-more]');if(more){const available=cards.filter(c=>category==='all'||c.dataset.v31Category===category).length;more.hidden=available<=8;more.setAttribute('aria-expanded',String(expanded));more.innerHTML=expanded?'Réduire les modes <span>↑</span>':'Afficher tous les modes <span>↓</span>';}};
 const handler=e=>{const f=e.target.closest('[data-v31-filter]'),more=e.target.closest('[data-v36-more]');if(f){category=f.dataset.v31Filter;expanded=false;zone.querySelectorAll('.v31-filter').forEach(x=>{const yes=x===f;x.classList.toggle('active',yes);x.setAttribute('aria-pressed',String(yes));});update();}else if(more){expanded=!expanded;update();}};
 zone.addEventListener('click',handler);update();cleanup=()=>zone.removeEventListener('click',handler);
}
