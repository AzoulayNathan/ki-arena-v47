import {modesMarkup,paintModes} from '../v17/mode-carousel.js';
import {asset} from '../arena/media.js';
import {ORDER,theme,horizon,worldSelectArt,paintTheme} from './theme.js';
import {heroForWorld,WORLD_LANDSCAPES} from '../v33/world-heroes.js';

const STORAGE_KEY='kiarena:look:v15:world';let active='DB',resumes={};
try{const w=localStorage.getItem(STORAGE_KEY);if(ORDER.includes(w))active=w;}catch{}
export const selectedWorld=()=>active;
const PORTRAITS={
 DB:[['Son Goku','Ultra Instinct','assets/v36/hero-goku-approved.png'],['Goku','Enfant','assets/v27/portraits/goku-child.webp'],['Vegeta','Ultra Ego','assets/v28/portraits/vegeta-ultra-ego.webp']],
 HXH:[['Killua','Godspeed','assets/v28/portraits/killua-godspeed.webp'],['Gon','Jajanken','assets/v25/portraits/hxh/hxh-gon-freecss-jajanken.webp'],['Killua','Godspeed','assets/v28/portraits/killua-godspeed.webp']],
 NARUTO:[['Naruto','Shippuden','assets/v31/corrected/naruto-naruto-uzumaki-shippuden-base.webp'],['Sasuke','Rinnegan','assets/v28/portraits/sasuke-rinnegan.webp']],
 ONEPIECE:[['Luffy','Gear 5','assets/v27/portraits/luffy-gear5.webp'],['Law','KROOM','assets/v28/portraits/law-kroom.webp'],['Nami','Zeus','assets/v28/portraits/nami-zeus.webp']],
 JOJO:[['Jotaro','Star Platinum','assets/v27/portraits/jotaro-star-platinum.webp'],['Jolyne','Stone Free','assets/v27/portraits/jolyne-stone-free.webp'],['Pucci','Made in Heaven','assets/v27/portraits/pucci-made-in-heaven.webp']],
 BERSERK:[['Guts','Guerrier noir','assets/v27/portraits/guts-black-swordsman.webp'],['Guts','Armure du Berserker','assets/v27/portraits/guts-berserker-armor.webp'],['Griffith','Faucon de lumière','assets/v27/portraits/griffith-hawk.webp']]
};
// Only vetted local images. No portrait from an unrelated universe is used as fallback.
const FALLBACK={DB:heroForWorld('DB'),HXH:heroForWorld('HXH'),NARUTO:heroForWorld('NARUTO'),ONEPIECE:heroForWorld('ONEPIECE'),JOJO:heroForWorld('JOJO'),BERSERK:heroForWorld('BERSERK')};
const seenHero=w=>(PORTRAITS[w]||[]).filter(p=>p&&p[2])[0]||[FALLBACK[w].name,FALLBACK[w].form,FALLBACK[w].portrait];
let index=0,rotation=null;
export function homeMarkup(saves={}){
 resumes=saves;const h=seenHero(active);
 return `<div class="v36-shell-home" id="v36-home" data-v36-world="${active}">
  <div class="v36-ambient" style="background-image:url('${asset('assets/v36/night-hub.webp')}')"></div><div class="v36-night-overlay"></div>
  <div class="v36-home-content"><aside class="v36-home-sidebar" aria-label="Accès rapides">
     <div class="v36-home-brow">KI ARENA <span>·</span> MULTIVERS</div>
     <button class="v36-side-link v36-primary" data-a="adventure">⚔ &nbsp; Jouer</button>
     <a class="v36-side-link" href="#v36-modes">◇ &nbsp; Modes</a>
     <button class="v36-side-link" data-a="collection">▤ &nbsp; Collection</button>
     <button class="v36-side-link" data-v192="packs">⬡ &nbsp; Packs</button>
   </aside>
   <section class="v36-home-stage" aria-label="Personnage à l'affiche">
    <div class="v36-home-spot" aria-hidden="true"></div><img class="v36-hero-portrait" src="${asset(h[2])}" alt="${h[0]} — ${h[1]}" loading="eager" onerror="this.classList.add('v36-no-image')"/>
    <div class="v36-hero-caption"><span class="v36-hero-title">${h[0]}</span><span class="v36-hero-form">${h[1]}</span></div>
    <div class="v36-hero-arrows"><button class="v36-hero-arrow" data-v36-feature="prev" aria-label="Précédent">‹</button><button class="v36-hero-arrow" data-v36-feature="next" aria-label="Suivant">›</button></div>
    <div class="v36-hero-dots" aria-hidden="true"><i class="active"></i><i></i><i></i></div>
   </section>
   <aside class="v36-home-right"><div class="v36-home-logo" aria-label="KI ARENA"><img class="v36-official-logo" src="${asset('assets/v36/ki-arena-wordmark.png')}" alt="KI ARENA"><small>Six univers. Une arène.</small></div>
    <button class="v36-panel v36-pack-panel" data-v192="packs"><div class="v36-panel-title">Packs <span>↗</span></div><div class="v36-pack-previews"><img src="${asset('assets/worlds/db/pack-closed.webp')}" alt="Pack Dragon Ball"><img src="${asset('assets/worlds/jojo/pack-closed.webp')}" alt="Pack JoJo"><img src="${asset('assets/worlds/onepiece/pack-closed.webp')}" alt="Pack One Piece"></div><small>Découvrir mes packs</small></button>
    <div class="v36-panel v36-info-panel"><div class="v36-panel-title">À découvrir</div><div class="v36-info-links"><button data-a="collection">4 867 cartes · Collection <span>→</span></button><button data-a="arcade">Arcade et mini-jeux <span>→</span></button></div></div>
   </aside></div>
  <section class="v36-home-worlds"><h2>Univers</h2><div class="v36-home-world-grid" role="group" aria-label="Univers"><!-- no invented card counts -->${ORDER.map((w,i)=>{const hh=heroForWorld(w);return `<button class="v31-world-btn v36-world-tile ${w===active?'active':''}" data-v15-world="${w}" aria-label="${theme(w).title}" aria-pressed="${w===active}"><span class="v36-world-bg" style="background-image:url('${asset('assets/v36/approved-world-'+w+'.webp')}')"></span><img src="${asset(hh.portrait)}" alt="" loading="lazy" onerror="this.hidden=true"><span class="v36-world-text"><small>0${i+1}</small><strong>${theme(w).title}</strong></span></button>`;}).join('')}</div></section>
 </div>${modesMarkup(active,saves)}`;
}
function showHero(i){const pool=PORTRAITS[active]||[];if(!pool.length)return;index=(i%pool.length+pool.length)%pool.length;const [name,form,src]=pool[index];const image=document.querySelector('.v36-hero-portrait');if(image){image.src=asset(src);image.alt=name+' — '+form;}const n=document.querySelector('.v36-hero-title'),f=document.querySelector('.v36-hero-form');if(n)n.textContent=name;if(f)f.textContent=form;document.querySelectorAll('.v36-hero-dots i').forEach((el,j)=>el.classList.toggle('active',j===index));}
function choose(w){active=ORDER.includes(w)?w:'DB';index=0;try{localStorage.setItem(STORAGE_KEY,active);}catch{}paintTheme(active);paintModes(active);
 const ambient=document.querySelector('.v36-ambient');if(ambient)ambient.style.backgroundImage=`url('${asset('assets/v36/night-hub.webp')}')`;
 document.querySelectorAll('.v36-world-tile').forEach(el=>{const on=el.dataset.v15World===active;el.classList.toggle('active',on);el.setAttribute('aria-pressed',String(on));});
 document.querySelectorAll('.v36-mode [data-world]').forEach(e=>e.dataset.world=active);
 const r=document.querySelector('.v31-mode-resume');if(r){r.hidden=!resumes[active];r.dataset.worlds=(resumes[active]||[active]).join(',');}
 showHero(index);
}
document.addEventListener('click',e=>{const w=e.target.closest('.v36-world-tile'),next=e.target.closest('[data-v36-feature]');if(w){e.preventDefault();choose(w.dataset.v15World);}if(next){e.preventDefault();showHero(index+(next.dataset.v36Feature==='next'?1:-1));}},true);
document.addEventListener('keydown',e=>{if(!e.target.matches?.('.v36-world-tile'))return;if(!['ArrowLeft','ArrowRight'].includes(e.key))return;e.preventDefault();const ix=ORDER.indexOf(e.target.dataset.v15World),w=ORDER[(ix+ORDER.length+(e.key==='ArrowRight'?1:-1))%ORDER.length];choose(w);document.querySelector(`.v36-world-tile[data-v15-world="${w}"]`)?.focus();},true);
function stopRotation(){if(rotation){clearInterval(rotation);rotation=null;}}
export function mountHome36(){stopRotation();if(!document.querySelector('#v36-home'))return;if(window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;rotation=setInterval(()=>{if(document.visibilityState==='visible'&&document.querySelector('#v36-home'))showHero(index+1);else if(!document.querySelector('#v36-home'))stopRotation();},11500);}
