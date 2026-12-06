/* FACE_DESIGN=v28-tmpl + v44-design-adapt-7r */
import {equipmentIcon} from '../v22/equipment-art.js';
import {reviewedArt} from './reviewed-art.js';
import {plainFinish,dropFinish} from './finish.js';
import {rawPortraitUrl,cardArtFallbackChain,equipmentArtUrl,asset} from '../v19/media.js';
import {normalizeEdition,RARITY_NAMES} from '../v19/card-spec.js';
const SEVEN_LABELS={common:'COMMUNE',uncommon:'PEU COMMUNE',rare:'RARE',super_rare:'SUPER RARE',epic:'ÉPIQUE',legendary:'LÉGENDAIRE',divine:'DIVINE'};
const TIERS7=['common','uncommon','rare','super_rare','epic','legendary','divine'];
const E=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const CAT_LABEL={arme:'Arme',armure:'Armure',outil:'Artefact',consommable:'Bonus',relique:'Relique'};
export const glyph=t=>/heal|regen|life/.test(t)?'＋':/shield|guard|intercept/.test(t)?'⬡':/stun|weaken/.test(t)?'ϟ':/counter/.test(t)?'↶':/focus|critical/.test(t)?'◎':'✦';
export function cardMarkup21(h,{seed='ARENA',skin,edition,equipment=false,legacyEffects: _legacyEffects=true,statsResolved=false}={}){
 const explicit=skin||h._collectionSkin||edition,finish=normalizeEdition(explicit)==='special'?'gold':['black','white'].includes(explicit)?explicit:explicit==='normal'?plainFinish(seed,h.id):dropFinish(seed,h.id),special=finish==='gold',rarity=h.rarity||(h.tier?['common','uncommon','rare','epic','legendary'][Math.max(0,Math.min(4,(h.tier|0)-1))]:'common'),level=1+Math.max(0,TIERS7.indexOf(h.rarity7||rarity));
 const visibleTier=h.rarity7||rarity,visibleLabel=SEVEN_LABELS[visibleTier]||RARITY_NAMES[rarity]||'OBJET';
 const reviewed=equipment?null:reviewedArt(h),candidate=equipment?'':rawPortraitUrl(h,{seed});
 // Keep the correct form-specific portrait first, but genuinely try every local fallback on load error.
 const candidates=equipment?[]:cardArtFallbackChain(h,{seed,raw:true,preferSpecial:false});
 const portraitCandidates=[...new Set([candidate,...candidates].filter(Boolean))];
 // Gear: scraped illustration first (assets/equipment/…). Pictogram only if no image. No notes / spell line on face.
 const forced=equipment&&h.portrait&&!/v44\/original|missing-object|v22\/equipment\//i.test(String(h.portrait))?h.portrait:'';
 const exactEq=equipment?(forced||(h.category==='relique'||h._relic?(h.asset||''):equipmentArtUrl(h))):'';
 const art=equipment
  ?(exactEq||asset(h.asset&&(h.category==='relique'||h._relic)?h.asset:equipmentIcon(h)))
  :(portraitCandidates[0]||'');
 const fallbackUrls=equipment?[]:portraitCandidates.filter(u=>u!==art);
 const specialMul=special&&!equipment&&!statsResolved&&!h.specialApplied&&(skin==='gold'||h._collectionSkin==='gold')?1.1:1;
 const atk=equipment?(h.atk?'+'+h.atk+'%':'—'):Math.round((h.attack||0)*specialMul);
 const hp=equipment?(h.shield?'+'+h.shield+'%':'—'):Math.round((h.currentHp??h.maxHp??0)*specialMul);
 const vit=equipment?(CAT_LABEL[h.category]||h.category||'Objet'):Math.round((h.speed||0)*specialMul);
 const form=equipment?(CAT_LABEL[h.category]||h.category||'Objet'):(h.form||h.universe);
 const isPhoto=equipment&&!!exactEq&&!/\.svg(\?|$)/i.test(String(exactEq));
 return '<span class="v19-face v21-face finish-'+finish+' rarity-'+E(visibleTier)+' rarity7-'+E(visibleTier)+(equipment?' v21-equipment':'')+(!isPhoto&&equipment?' v21-icon-face':'')+'" data-card-id="'+E(h.id)+'" data-v19-seed="'+E(seed)+'" data-finish="'+finish+'" data-edition="'+(special?'special':'normal')+'" data-rarity="'+E(rarity)+'" data-rarity7="'+E(visibleTier)+'" data-fx="'+(level+(special?1:0))+'" data-equipment="'+(equipment?1:0)+'" role="img" aria-label="'+E(h.name)+' · '+visibleLabel+' · '+(finish==='white'?'blanche':special?'dorée':'noire')+'"><span class="v21-card-art'+(!isPhoto&&equipment?' v21-icon-art':'')+'">'+(art?'<img class="'+(equipment?(isPhoto?'v21-equip-photo':'v21-equip-icon'):'')+'" src="'+E(art)+'" '+(h.catalogVersion===25&&h.universe==='JOJO'&&reviewed?.path?.startsWith('assets/v25/reviewed/')?'style="object-position:50% 0%!important" ':'')+'loading="lazy" decoding="async" alt="'+E(h.name)+'" data-fallbacks="'+E(fallbackUrls.join('|'))+'" onerror="const a=(this.dataset.fallbacks||\'\').split(\'|\').filter(Boolean);if(a.length){this.src=a.shift();this.dataset.fallbacks=a.join(\'|\')}else{this.hidden=true;this.parentElement.classList.add(\'missing\')}">':'')+'<span class="v21-art-placeholder">'+E(h.name.split(/\s+/).map(x=>x[0]).slice(0,2).join(''))+'</span></span><span class="v21-card-top"><b>KI ARENA</b><span>'+visibleLabel+'</span></span><span class="v21-rarity-fx" aria-hidden="true"></span>'+((h.effects||[]).length?'<span class="v37-effect-count" title="'+E((h.effects||[]).map(e=>e.name).join(' · '))+'" aria-label="'+(h.effects||[]).length+' capacités">✦ '+(h.effects||[]).length+'</span>':'')+Array.from({length:Math.max(1,level)+(special?1:0)},(_,i)=>'<i class="v24-rarity-layer layer-'+(i<level?Math.min(i+1,7):'special')+'" aria-hidden="true"></i>').join('')+''+''+'<span class="v21-card-copy"><strong>'+E(h.name)+'</strong><span class="v21-card-form">'+E(form)+'</span><span class="v21-card-stats"><b class="v21-atk" title="Attaque"><i><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m19 2 3 1-1 5-10 10-3-3L19 2ZM6 13l5 5-2 2-2-2-4 4-2-2 4-4-2-2 3-1Z"/></svg></i>'+atk+'</b><small class="v21-speed" title="Vitesse">'+(equipment?E(vit):'ϟ '+vit)+'</small><b class="v21-hp" title="Points de vie"><i>♥</i>'+hp+'</b></span></span><span class="v21-reflection" aria-hidden="true"></span></span>';
}
let installed=false;
export function hydrateCards21(root=document){
 root.querySelectorAll('.v21-face').forEach(el=>el.dataset.ready='true');
 if(installed)return;installed=true;let frame=0,pending=null;
 const reduced=()=>matchMedia('(prefers-reduced-motion:reduce)').matches;
 document.addEventListener('pointermove',e=>{if(e.pointerType==='touch'||reduced())return;const card=e.target.closest('.v21-face');if(!card||card.closest('.a-battlefield,.v14-thumb'))return;const b=card.getBoundingClientRect();pending={card,x:(e.clientX-b.left)/b.width*2-1,y:(e.clientY-b.top)/b.height*2-1};if(!frame)frame=requestAnimationFrame(()=>{frame=0;if(!pending)return;const {card,x,y}=pending;card.style.setProperty('--rx',-y*5+'deg');card.style.setProperty('--ry',x*8+'deg');card.style.setProperty('--shine-x',(x+1)*50+'%');card.style.setProperty('--shine-y',(y+1)*50+'%');});},{passive:true});
 document.addEventListener('pointerout',e=>{const card=e.target.closest?.('.v21-face');if(card&&!card.contains(e.relatedTarget)){card.style.removeProperty('--rx');card.style.removeProperty('--ry');if(pending?.card===card)pending=null;}},{passive:true});
}

let touchCard=null;
if(typeof document!=='undefined'){
 document.addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'||matchMedia('(prefers-reduced-motion:reduce)').matches)return;const card=e.target.closest('.v21-face');if(!card||card.closest('.a-card,.a-battlefield'))return;touchCard={card,x:e.clientX,y:e.clientY,dx:0,dy:0};},{passive:true});
 document.addEventListener('pointermove',e=>{if(!touchCard||e.pointerType!=='touch')return;const s=touchCard;s.dx=e.clientX-s.x;s.dy=e.clientY-s.y;s.card.style.setProperty('--ry',Math.max(-8,Math.min(8,s.dx/7))+'deg');s.card.style.setProperty('--rx',Math.max(-5,Math.min(5,-s.dy/9))+'deg');},{passive:true});
 const release=()=>{if(!touchCard)return;const s=touchCard;touchCard=null;s.card.style.removeProperty('--rx');s.card.style.removeProperty('--ry');if(Math.abs(s.dx)>20||Math.abs(s.dy)>20){const b=s.card.closest('button');if(b){b.dataset.v19Dragged='1';setTimeout(()=>delete b.dataset.v19Dragged,80);}}};
 document.addEventListener('pointerup',release,{passive:true});document.addEventListener('pointercancel',release,{passive:true});
}
