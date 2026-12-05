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
 const exactEq=equipment?(h.category==='relique'||h._relic?(h.asset||''):equipmentArtUrl(h)):'';
 const art=equipment
  ?(exactEq||asset(h.asset&&(h.category==='relique'||h._relic)?h.asset:equipmentIcon(h)))
  :(portraitCandidates[0]||'');
 const fallbackUrls=equipment?[]:portraitCandidates.filter(u=>u!==art);
 const specialMul=special&&!equipment&&!statsResolved&&