// Presentation only: never changes damage, RNG, rewards or the combat event stream.
const palettes={DB:'#73ccff',ONEPIECE:'#ffc16b',NARUTO:'#f6a14a',HXH:'#87e4c2',JOJO:'#d1a0ff',BERSERK:'#f07870'};
export const packColors=['#adb3bb','#73c6a2','#66b0ff','#b59aeb','#f05267','#e9bb60','#fff0c7'];
export const rankOf=r=>Math.max(0,['common','uncommon','rare','super_rare','epic','legendary','divine'].indexOf(r));
export function attackProfile(e,h={}){
 const op=String(e.tactic||e.visual||e.effect||'').toLowerCase(),n=String(e.message||'').toLowerCase();
 const tag=op+' '+n, t=e.type;
 const world=h.universe||String(h.id||'').split(':')[0],color=palettes[world]||'#e5b981',weapon=/:g\d+:/.test(e.effect||'');
 let family='punch';
 if(t==='ko')family='ko';else if(t==='revive')family='revive';else if(t==='heal')family='heal';else if(t==='shield')family='shield';else if(t==='dot')family='dot';else if(t==='skip'||t==='dodge')family='control';
 else if(/kamehameha|garlic|galick|final flash|rayon|beam|masenko|makank|getsuga/.test(tag))family='beam';
 else if(/barrage|multi|echo|clone|chain|rafale|rebond|frappe écho/.test(tag))family='multi';
 else if(weapon||/slash|shatter|pierce|sever|lame|tranch|épée|sabre|katana|fracture/.test(tag))family='slash';
 else if(/poison|burn|bleed|saignement|brûlure|toxin/.test(tag))family='dot';
 else if(t==='critical')family='critical';else if(t==='counter_hit')family='counter';
 else if(t==='buff'||/haste|rally|transform|inspire|accélération/.test(tag))family='buff';
 else if(t==='status'||/silence|stun|slow|mark|weaken|time|contrôle/.test(tag))family='control';
 else if(t==='skill'||t==='ultimate'||t==='phase')family='aura';
 else if(t==='skill_hit')family='blast';
 const colors={heal:'#79f0ac',revive:'#dcfca7',shield:'#70d9ff',dot:'#de8dd8',control:'#b7a5ff',ko:'#ff676b',critical:'#ffda7c',counter:'#ffb56d'};
 return {family,color:colors[family]||color,weapon,rank:rankOf(h.rarity7||h.rarity),heavy:t==='critical'||t==='ko'||t==='ultimate'||Number(e.damage)>100};
}
const sfx={
 hit:[['triangle',155,42,.16,.17]],skill_hit:[['sawtooth',140,36,.24,.1],['triangle',430,60,.18,.1]],ultimate:[['sine',120,480,.35,.08],['triangle',240,720,.28,.05]],status:[['sine',680,170,.24,.07],['triangle',280,250,.19,.04]],skip:[['sine',680,170,.18,.05]],dodge:[['triangle',250,110,.13,.1]],phase:[['sine',120,480,.3,.08]],cleanse:[['sine',330,660,.2,.06]],
 punch:[['triangle',155,42,.16,.17]],slash:[['sawtooth',780,130,.15,.06],['triangle',100,36,.12,.1]],beam:[['sine',180,970,.23,.09],['triangle',430,110,.3,.08]],multi:[['square',240,95,.075,.035],['triangle',330,90,.09,.08,.08],['triangle',120,40,.12,.12,.17]],blast:[['sawtooth',140,36,.24,.1],['triangle',430,60,.18,.1]],critical:[['triangle',320,42,.23,.15],['sine',820,134,.13,.08]],counter:[['triangle',250,110,.13,.1],['sine',520,210,.16,.07]],heal:[['sine',330,660,.22,.07],['sine',495,990,.26,.05,.08]],shield:[['sine',840,330,.18,.07],['triangle',240,180,.21,.08]],dot:[['triangle',190,65,.2,.05]],control:[['sine',680,170,.24,.07],['triangle',280,250,.19,.04]],buff:[['triangle',196,392,.22,.06],['sine',392,784,.25,.06,.08]],aura:[['sine',120,480,.35,.08],['triangle',240,720,.28,.05]],ko:[['triangle',115,29,.46,.13],['sine',80,35,.42,.09]],revive:[['sine',220,880,.4,.09]],low:[['sine',92,70,.15,.07],['sine',92,68,.15,.06,.24]],combat:[['triangle',98,49,.33,.13],['sine',196,392,.32,.08,.12],['triangle',330,440,.25,.06,.25]],boss:[['sawtooth',98,44,.4,.08],['triangle',147,73,.4,.08,.15]],event:[['sine',349,523,.27,.06],['sine',440,659,.25,.05,.14]],reward:[['sine',392,523,.23,.07],['sine',523,784,.24,.06,.09]],pack:[['triangle',110,250,.32,.1],['sine',260,920,.42,.06,.14],['triangle',660,140,.18,.13,.56]],reveal0:[['sine',440,660,.19,.07]],reveal1:[['sine',440,880,.24,.08]],reveal2:[['triangle',330,660,.22,.07],['sine',520,1040,.25,.06,.1]],reveal3:[['sine',392,784,.24,.08],['triangle',523,1046,.27,.06,.13]],reveal4:[['triangle',220,440,.32,.08],['sine',523,1046,.36,.07,.17]],reveal5:[['triangle',196,392,.36,.1],['sine',392,784,.32,.08,.12],['sine',587,1174,.35,.06,.25]],reveal6:[['triangle',130,260,.4,.1],['sine',392,784,.35,.08,.12],['sine',523,1046,.35,.08,.25],['sine',784,1568,.45,.06,.38]]};
export function sound47(ctx,type){const notes=sfx[type];if(!ctx||!notes)return false;const time=ctx.currentTime;
 const bus=ctx.createGain();bus.gain.value=.5;bus.connect(ctx.destination);
 let end=0;
 for(const [shape,start,finish,len,amp,delay=0] of notes){const t=time+delay,o=ctx.createOscillator(),g=ctx.createGain();o.type=shape;o.frequency.setValueAtTime(start,t);o.frequency.exponentialRampToValueAtTime(Math.max(25,finish),t+len*.85);g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(amp,t+.015);g.gain.exponentialRampToValueAtTime(.0001,t+len);o.connect(g).connect(bus);o.start(t);o.stop(t+len+.02);end=Math.max(end,delay+len);}
 setTimeout(()=>{try{bus.disconnect()}catch{}},Math.ceil(end*1000)+100);return true;}
export function atmosphere(act=0){const v=((act%6)+6)%6;return `<div class="v47-atmosphere env47-${v}" aria-hidden="true">${Array.from({length:18},(_,i)=>`<i style="--x:${(i*37+11)%100}%;--y:${(i*23+17)%100}%;--s:${2+i%4}px;--d:${7+i%7}s;--delay:-${i*.6}s"></i>`).join('')}</div>`}
const center=el=>{const r=el.getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height*.46}};
export function animate47(e,actor,target,profile,{speed=1,motion=true}={}){
 if(!motion||!target)return;
 const pos=center(target),src=actor?center(actor):pos,f=profile.family,scale=profile.heavy?1.4:1, duration=Math.max(140,650/speed);
 const layer=document.createElement('div');layer.className='fx47-layer';document.body.append(layer);
 const spawn=(cls,x,y,extra={})=>{const el=document.createElement('span');el.className=cls;Object.assign(el.style,{left:x+'px',top:y+'px'});el.style.setProperty('--color',profile.color);el.style.setProperty('--dur',duration+'ms');for(const [k,v] of Object.entries(extra))el.style.setProperty(k,v);layer.append(el);return el};
 const size=Math.round((profile.heavy?150:95)*scale)+'px';
 const positive=['heal','shield','buff','aura','revive','control'].includes(f);
 if(actor&&actor!==target&&!positive&&!['beam','dot','ko'].includes(f)&&actor.animate){const dx=(pos.x-src.x)*.66,dy=(pos.y-src.y)*.45;actor.style.zIndex='25';const anim=actor.animate([{transform:'none'},{transform:`translate(${dx}px,${dy}px) scale(${profile.heavy?1.16:1.07})`,offset:.35},{transform:'none'}],{duration,easing:'cubic-bezier(.15,.7,.25,1)'});anim.onfinish=anim.oncancel=()=>actor.style.zIndex='';}
 if(f==='beam'){const dx=pos.x-src.x,dy=pos.y-src.y;const ray=spawn('fx47-ray',src.x,src.y,{'--thick':(profile.heavy?25:13)+'px'});ray.style.width=Math.hypot(dx,dy)+'px';ray.style.transform=`rotate(${Math.atan2(dy,dx)}rad)`;}
 if(f==='slash'||f==='counter')spawn('fx47-slash',pos.x,pos.y,{'--size':size});
 if(positive||f==='critical'||f==='blast'||f==='ko')spawn('fx47-ring',pos.x,pos.y,{'--size':size});
 if(!positive||f==='revive')spawn('fx47-hit',pos.x,pos.y,{'--size':size});
 if(f==='multi'){for(let i=0;i<3;i++){const hit=spawn('fx47-hit',pos.x+(i-1)*23,pos.y+(i%2)*18,{'--size':'72px'});hit.style.animationDelay=(i*100/speed)+'ms';}} // visual echoes only, no extra damage
 for(let i=0;i<(profile.heavy?14:7);i++){const angle=i*2.399,dist=(profile.heavy?85:55)+i*2;spawn('fx47-spark',pos.x,pos.y,{'--dx':Math.cos(angle)*dist+'px','--dy':Math.sin(angle)*dist+'px'});}
 if(profile.weapon||e.tactic||f==='ko'||f==='critical'){const cap=spawn('fx47-caption',pos.x,pos.y-30);cap.textContent=f==='ko'?'K.O.':profile.weapon?'ÉQUIPEMENT':String(e.message||'').split(' · ')[1]?.split(' : ')[0]||'';}
 if(target.animate){if(f==='ko'){target.animate([{filter:'brightness(1.7)',transform:'scale(1.03)'},{filter:'grayscale(1) brightness(.6)',transform:'translateY(12px) scale(.96)'},{transform:'none',filter:'none'}],{duration});}else if(!positive){target.animate([{transform:'none'},{transform:'translateX(9px)',filter:'brightness(1.8)'},{transform:'translateX(-5px)'},{transform:'none'}],{duration:duration*.75});}}
 setTimeout(()=>layer.remove(),duration+250);
}
