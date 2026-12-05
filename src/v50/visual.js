
import {PROFILES,delayFor} from './profiles.js';
const TAU=Math.PI*2,clamp=x=>Math.max(0,Math.min(1,x)),lerp=(a,b,t)=>a+(b-a)*t;
const P=(a,b,t)=>({x:lerp(a.x,b.x,t),y:lerp(a.y,b.y,t)});
const at=(x,y)=>({x,y});
function rng(seed){return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}}
export function drawFrame(ctx,p,a,b,t,size=1){
 const f=p.family, col=p.color, R=rng(p.seed||123), d=Math.hypot(b.x-a.x,b.y-a.y), angle=Math.atan2(b.y-a.y,b.x-a.x), fade=Math.sin(Math.PI*clamp(t)), hit=clamp((t-.35)/.65), S=72*size;
 const target=t>.34?b:a;
 function line(pts,c=col,w=3,alpha=1){if(pts.length<2)return;ctx.save();ctx.globalAlpha=clamp(alpha);ctx.lineJoin='round';ctx.lineCap='round';ctx.strokeStyle=c;ctx.shadowColor=c;ctx.shadowBlur=12*size;ctx.lineWidth=w*size;ctx.beginPath();ctx.moveTo(pts[0].x,pts[0].y);for(const q of pts.slice(1))ctx.lineTo(q.x,q.y);ctx.stroke();ctx.restore()}
 function ring(q,r,c=col,w=2,alpha=1,sy=1,start=0,end=TAU){ctx.save();ctx.globalAlpha=clamp(alpha);ctx.translate(q.x,q.y);ctx.scale(1,sy);ctx.strokeStyle=c;ctx.shadowColor=c;ctx.shadowBlur=10*size;ctx.lineWidth=w*size;ctx.beginPath();ctx.arc(0,0,Math.max(1,r),start,end);ctx.stroke();ctx.restore()}
 function glow(q,r,c=col,alpha=1){ctx.save();ctx.globalAlpha=clamp(alpha);let g=ctx.createRadialGradient(q.x,q.y,0,q.x,q.y,Math.max(1,r));g.addColorStop(0,'#ffffff');g.addColorStop(.17,c);g.addColorStop(1,'transparent');ctx.fillStyle=g;ctx.fillRect(q.x-r,q.y-r,2*r,2*r);ctx.restore()}
 function poly(q,r,n,c=col,rot=0,alpha=1){const pts=Array.from({length:n+1},(_,i)=>at(q.x+Math.cos(i*TAU/n+rot)*r,q.y+Math.sin(i*TAU/n+rot)*r));line(pts,c,2,alpha)}
 function spark(q,n=14,c=col,progress=hit){for(let i=0;i<n;i++){let z=R()*TAU,r=(.3+R())*S*progress;let u=at(q.x+Math.cos(z)*r,q.y+Math.sin(z)*r);line([u,at(u.x+Math.cos(z)*14*size,u.y+Math.sin(z)*14*size)],c,1.3,1-progress)}}
 function arc(q,r,rot=0,c=col,w=9,alpha=fade){ring(q,r,c,w,alpha,1,rot-1.08,rot+1.08);ring(q,r,c,2,alpha,1,rot-1.3,rot+1.3)}
 function bolt(a,b,c=col,w=3,alpha=fade){let points=[a];for(let i=1;i<9;i++){let q=P(a,b,i/9),off=(R()-.5)*S*.6;points.push(at(q.x-Math.sin(angle)*off,q.y+Math.cos(angle)*off))}points.push(b);line(points,c,w+4,alpha*.3);line(points,'#f8f6ff',w,alpha)}
 function orbit(q,n,r,c=col,progress=t){for(let i=0;i<n;i++){const z=i*TAU/n+progress*TAU;glow(at(q.x+Math.cos(z)*r,q.y+Math.sin(z)*r*.55),12*size,c,fade)}}
 function trail(q,dir=angle,n=5,c=col){for(let i=0;i<n;i++){let z=i*9*size;line([at(q.x-Math.cos(dir)*(z+35),q.y-Math.sin(dir)*(z+35)),at(q.x-Math.cos(dir)*z,q.y-Math.sin(dir)*z)],c,2,fade*(1-i/n))}}
 function rise(q,n=12,c=col){for(let i=0;i<n;i++){let off=(R()-.5)*S*1.6,yy=((t+R())%1)*S*1.7;glow(at(q.x+off,q.y+S*.65-yy),7*size,c,fade)}}
 function star(q,r,c=col){for(let i=0;i<4;i++){let z=i*Math.PI/4;line([at(q.x-Math.cos(z)*r,q.y-Math.sin(z)*r),at(q.x+Math.cos(z)*r,q.y+Math.sin(z)*r)],c,i%2?1.5:3,fade)}}
 function shield(q,r=S){poly(q,r,6,col,Math.PI/6,fade);poly(q,r*.85,6,'#edffff',Math.PI/6,fade*.9);for(let i=0;i<6;i++)poly(at(q.x+Math.cos(i*TAU/6)*r*.5,q.y+Math.sin(i*TAU/6)*r*.5),r*.28,6,col,0,fade*.6)}
 switch(f){
 case 'punch':{const q=P(a,b,clamp(t*2.7));trail(q);if(t>.28){star(b,S*.5*(1+hit));spark(b,10);glow(b,S*.55, col,1-hit)}break}
 case 'kick':{let q=P(a,b,clamp(t*2.7));arc(q,S*.72,angle+Math.PI*.65-t*Math.PI,col,10,fade);if(t>.36){arc(b,S*.5,angle,col,5,fade);spark(b,13)}break}
 case 'uppercut':{let q=P(a,b,clamp(t*2.5));line([at(q.x-S*.28,q.y+S*.55),at(q.x,q.y),at(q.x+S*.12,q.y-S*.65)],col,8,fade);if(t>.35){star(at(b.x,b.y-S*.25*hit),S*.62);for(let i=0;i<8;i++){let x=b.x+(R()-.5)*S;line([at(x,b.y-S*hit),at(x,b.y-S*hit-S*.28)],col,2,1-hit)}}break}
 case 'rush':{let q=P(a,b,clamp(t*3.1));trail(q,angle,9,'#bdeeff');line([a,q],col,3,fade);if(t>.35){ring(b,S*(.2+hit),col,5,1-hit);spark(b,14)}break}
 case 'sweep':{const q=at(b.x,b.y+S*.55);arc(q,S*.83,Math.PI+t*1.6,col,8,fade);ring(q,S*(.35+hit),col,3,1-hit,.24);spark(q,12);break}
 case 'heavy':{if(t<.35)glow(a,S*(.3+t),'#ffc591',t*2);else{ring(at(b.x,b.y+S*.55),S*(.3+hit*1.7),col,5,1-hit,.32);for(let i=0;i<8;i++){let z=i*TAU/8;line([b,at(b.x+Math.cos(z)*S*hit*1.8,b.y+Math.sin(z)*S*hit*.6)],'#e5b79b',3,1-hit)}spark(b,25);glow(b,S, col,1-hit)}break}
 case 'slash':{let q=P(a,b,clamp(t*2.4));arc(q,S*.72,angle-1+t*2,col,10,fade);if(t>.4){line([at(b.x-S*.7,b.y+S*.8),at(b.x+S*.7,b.y-S*.8)],'#fff',3,1-hit);spark(b,12)}break}
 case 'projectile':{let q=P(a,b,clamp((t-.12)*2.6));trail(q,angle,4);glow(q,9*size,col,fade);if(t<.2)star(a,S*.35);if(t>.5)spark(b,9);break}
 case 'beam':{if(t<.25){orbit(a,8,S*.45*(1-t),col);glow(a,S*.45,col,t*4)}else{let q=P(a,b,clamp((t-.25)*6));line([a,q],col,26,fade*.7);line([a,q],'#ecffff',10,fade);bolt(a,q,col,1.5,fade*.5);glow(q,S*.65,col,fade);ring(b,S*(.5+hit),col,4,1-hit)}break}
 case 'multi':{const q=P(a,b,clamp(t*3));trail(q,angle,8);arc(b,S*.53,angle+t*2,col,6,fade);star(b,S*.35);spark(b,8);break}
 case 'blast':{if(t<.4){let q=P(a,b,t/.4);glow(q,S*.42,col,fade);orbit(q,4,S*.25)}else{for(let i=0;i<9;i++){let z=i*TAU/9;glow(at(b.x+Math.cos(z)*S*hit,b.y+Math.sin(z)*S*hit),S*.46,col,1-hit)}ring(b,S*(.3+hit*2),col,6,1-hit);spark(b,30)}break}
 case 'critical':{star(b,S*(.6+hit),'#ffe88d');poly(b,S*(.6+hit),4,'#fff5b4',Math.PI/4,fade);spark(b,27);break}
 case 'counter':{ring(a,S*.5,col,4,fade);let q=P(a,b,clamp(t*2.6));arc(q,S*.62,angle+Math.PI,col,10,fade);spark(b,10);break}
 case 'heal':{ring(at(b.x,b.y+S*.6),S*.75,col,3,fade,.36);rise(b,20);for(let i=0;i<3;i++){let q=at(b.x+(i-1)*S*.42,b.y-S*t+i*7);line([at(q.x-9,q.y),at(q.x+9,q.y)],'#e0ffdc',3,fade);line([at(q.x,q.y-9),at(q.x,q.y+9)],'#e0ffdc',3,fade)}break}
 case 'shield':shield(b,S*(.35+.55*clamp(t*3)));break;
 case 'buff':{rise(b,15);for(let i=0;i<3;i++){let y=b.y+S*.45-((t+i/3)%1)*S*1.5;line([at(b.x-S*.35,y+13),at(b.x,y-10),at(b.x+S*.35,y+13)],col,5,fade)}break}
 case 'control':{for(let i=0;i<3;i++)orbit(b,4,S*(.4+i*.16),col,t+i*.17);poly(b,S*.75,8,col,t,fade);break}
 case 'dot':{for(let i=0;i<14;i++){let z=R()*TAU,r=R()*S*.55;glow(at(b.x+Math.cos(z)*r,b.y+Math.sin(z)*r-S*t*.4),5*size,col,fade)}break}
 case 'aura':{for(let i=0;i<13;i++){let z=i*TAU/13+t;line([at(a.x+Math.cos(z)*S*.3,a.y+Math.sin(z)*S*.3),at(a.x+Math.cos(z)*S*(.7+t*.65),a.y+Math.sin(z)*S*(.7+t*.65))],col,3,fade)}ring(at(a.x,a.y+S*.5),S*(.6+t*.55),col,4,fade,.33);rise(a,22);break}
 case 'revive':{for(let i=0;i<8;i++){let z=i*TAU/8;line([at(b.x+Math.cos(z)*S*.8,b.y+S*.6),at(b.x+Math.cos(z)*S*.2,b.y-S*1.3)],col,2,fade)}glow(b,S*.85,'#d7ffe0',fade);orbit(b,8,S*.7);break}
 case 'ko':{let q=at(b.x,b.y-S*t);for(let i=0;i<22;i++){let z=R()*TAU;poly(at(b.x+Math.cos(z)*S*t*(.3+R()),b.y+Math.sin(z)*S*t*.8-S*t*.5),3+R()*6,3,col,z,1-t)}ring(at(b.x,b.y+S*.6),S*(.5+t),col,2,1-t,.3);glow(q,S*.35,col,1-t);break}
 case 'low':{ring(b,S*.7,col,3,fade);ring(b,S*(.7+t*.25),col,2,1-t);break}
 case 'weapon':{poly(a,S*.65,4,col,0,fade);star(a,S*.7);arc(a,S*.85,t*TAU,col,5,fade);break}
 case 'combat':{for(let i=0;i<2;i++){let q=i?b:a;ring(at(q.x,q.y+S*.6),S*(.5+t),col,4,fade,.3);rise(q,16)}line([a,b],'#fff4d8',2,fade*.45);break}
 case 'boss':{for(let i=0;i<4;i++)ring(b,S*(.4+i*.3+t),col,3,fade*.65);for(let i=0;i<7;i++)bolt(at(b.x+(i-3)*S*.35,b.y-S*2),b,col,2,fade);break}
 case 'fire':{for(let i=0;i<16;i++){let x=b.x+(R()-.5)*S*1.5,y=b.y+S*.65-((t+R())%1)*S*1.6;glow(at(x,y),S*(.12+R()*.22),i%2?'#ff3b0a':'#ffb83c',fade);line([at(x,y+15),at(x+Math.sin(i+t*8)*10,y-18)],'#ffda82',2,fade)}break}
 case 'poison':{for(let i=0;i<15;i++){let z=R()*TAU,r=R()*S*.8;let q=at(b.x+Math.cos(z)*r,b.y+Math.sin(z)*r-t*30);ring(q,5+R()*12,col,2,fade);glow(q,17*size,'#74a829',fade*.55)}break}
 case 'bleed':{for(let i=0;i<16;i++){let z=R()*TAU,r=S*t*(.3+R());let q=at(b.x+Math.cos(z)*r,b.y+Math.sin(z)*r+t*t*S*.6);line([at(q.x,q.y-7),q],'#ef2852',3,1-t)}arc(b,S*.6,angle,col,5,fade);break}
 case 'freeze':{for(let i=0;i<7;i++){let z=i*TAU/7;poly(at(b.x+Math.cos(z)*S*.47,b.y+Math.sin(z)*S*.47),S*.22,6,col,z,fade);line([b,at(b.x+Math.cos(z)*S*.85,b.y+Math.sin(z)*S*.85)],'#e7fdff',2,fade)}break}
 case 'chain':{for(let i=0;i<12;i++){let q=P(a,b,i/11);q.y+=Math.sin(i*.8+t*4)*S*.15;ring(q,S*.13,col,4,fade,.65);ring(q,S*.1,'#e4e6f4',1.5,fade,.65)}poly(b,S*.62,4,col,Math.PI/4,fade);break}
 case 'gravity':{for(let i=0;i<4;i++)ring(b,S*(1.55-i*.25)*(1-.55*t),col,3,fade,.55);glow(b,S*.5,'#4e206d',fade);for(let i=0;i<9;i++){let z=i*TAU/9;line([at(b.x+Math.cos(z)*S*(1-t),b.y+Math.sin(z)*S*(1-t)),b],col,2,fade)}break}
 case 'silence':{poly(b,S*.64,6,col,t*.4,fade);poly(b,S*.64,3,col,Math.PI/2,fade);poly(b,S*.64,3,col,-Math.PI/2,fade);line([at(b.x-S*.5,b.y),at(b.x+S*.5,b.y)],'#fff',5,fade);break}
 case 'mark':{ring(b,S*.65,col,2,fade);ring(b,S*.35,col,2,fade);for(let i=0;i<4;i++){let z=i*Math.PI/2;line([at(b.x+Math.cos(z)*S*.42,b.y+Math.sin(z)*S*.42),at(b.x+Math.cos(z)*S*.9,b.y+Math.sin(z)*S*.9)],col,3,fade)}break}
 case 'fracture':{shield(b,S*.75);for(let i=0;i<8;i++){let z=i*TAU/8;poly(at(b.x+Math.cos(z)*S*hit*1.3,b.y+Math.sin(z)*S*hit*1.3),S*.18,3,col,z,fade)}break}
 case 'drain':{for(let i=0;i<6;i++){let q=P(b,a,clamp(t*1.6-i*.07));q.y+=Math.sin(t*7+i)*S*.25;glow(q,S*.16,col,fade)}ring(b,S*(.9-.5*t),col,3,fade);glow(a,S*.45,col,fade);break}
 case 'cleanse':{for(let i=0;i<4;i++)ring(b,S*(.2+t+i*.13),'#d8ffdf',2,fade);for(let i=0;i<10;i++){let z=R()*TAU;star(at(b.x+Math.cos(z)*S*t,b.y+Math.sin(z)*S*t),6*size,'#ffffff')}break}
 case 'haste':{for(let i=0;i<9;i++){let q=at(b.x+(R()-.5)*S,b.y+(R()-.5)*S);line([at(q.x-S*.7*t,q.y),at(q.x+S*.6,q.y)],col,2,fade)}orbit(b,5,S*.65,col,t*2);break}
 case 'dodge':{for(let i=0;i<3;i++){let q=at(a.x+(i-1)*S*.37,a.y);ring(q,S*.35,col,2,fade*(1-i*.2));trail(q,angle,4,col)}break}
 case 'lightning':{bolt(a,b,col,4,fade);for(let i=0;i<4;i++)bolt(at(b.x+(i-1.5)*S*.48,b.y-S*1.5),b,col,2,fade);glow(b,S*.5,col,fade);break}
 case 'vortex':{const pts=Array.from({length:60},(_,i)=>{let z=i*.25+t*TAU,r=S*i/60;return at(b.x+Math.cos(z)*r,b.y+Math.sin(z)*r*.72)});line(pts,col,4,fade);orbit(b,6,S*.85);break}
 case 'summon':{for(let i=0;i<3;i++){let q=at(a.x+(i-1)*S*.65,a.y-S*.25);poly(q,S*.32,5,col,t,fade);let k=P(q,b,clamp(t*1.7));trail(k,angle,3);glow(k,14*size,col,fade)}break}
 case 'time':{ring(b,S*.75,col,4,fade);for(let i=0;i<12;i++){let z=i*TAU/12;line([at(b.x+Math.cos(z)*S*.62,b.y+Math.sin(z)*S*.62),at(b.x+Math.cos(z)*S*.74,b.y+Math.sin(z)*S*.74)],'#e0f7ff',2,fade)}line([b,at(b.x+Math.cos(t*TAU*2)*S*.55,b.y+Math.sin(t*TAU*2)*S*.55)],col,4,fade);break}
 case 'execute':{line([at(b.x-S,b.y-S),at(b.x+S,b.y+S)],col,10,fade);line([at(b.x-S,b.y+S),at(b.x+S,b.y-S)],'#fff0d4',6,fade);spark(b,20);break}
 case 'transfer':{for(let i=0;i<7;i++){let q=P(a,b,clamp(t*1.6-i*.07));poly(q,S*.12,6,col,i,fade)}shield(b,S*.7);break}
 case 'team':{ring(at(b.x,b.y+S*.6),S*(.5+t*1.4),col,4,fade,.35);for(let i=0;i<6;i++){let x=b.x+(i-2.5)*S*.42;line([at(x,b.y+S*.65),at(x,b.y-S*.9)],col,2,fade)}rise(b,16);break}
 case 'stealth':{for(let i=0;i<8;i++){let z=i*TAU/8+t;ring(at(b.x+Math.cos(z)*S*.35,b.y+Math.sin(z)*S*.48),S*.25,col,2,fade*.6)}break}
 case 'icebreak':{for(let i=0;i<18;i++){let z=R()*TAU;poly(at(b.x+Math.cos(z)*S*t,b.y+Math.sin(z)*S*t),S*.12,3,col,z,1-t)}break}
 case 'eclipse':{ctx.save();ctx.globalAlpha=fade*.9;ctx.fillStyle='#160c29';ctx.beginPath();ctx.arc(b.x,b.y-S*.25,S*.64,0,TAU);ctx.fill();ctx.restore();ring(at(b.x,b.y-S*.25),S*.66,col,5,fade);for(let i=0;i<4;i++)arc(b,S*(.8+i*.14),t*TAU+i*1.5,col,3,fade);break}
 case 'ricochet':{let m=at((a.x+b.x)/2,(a.y+b.y)/2-S*.75),pts=[a,m,b];line(pts,col,4,fade);let q=t<.5?P(a,m,t*2):P(m,b,(t-.5)*2);glow(q,13*size,col,fade);star(m,S*.25);break}
 case 'water':{for(let j=0;j<4;j++){let pts=Array.from({length:30},(_,i)=>at(b.x+(i/29-.5)*S*2,b.y+Math.sin(i*.28+t*TAU+j)*S*.2+j*9-S*.25));line(pts,j%2?'#d7ffff':col,4,fade)}break}
 case 'wind':{for(let j=0;j<5;j++)arc(P(a,b,clamp(t*1.5-j*.1)),S*(.35+j*.1),angle+Math.PI/2,col,3,fade);break}
 case 'earth':{for(let i=0;i<10;i++){let x=b.x+(i-4.5)*S*.16;poly(at(x,b.y+S*.65-Math.sin(t*Math.PI)*(R()+.3)*S),S*(.1+R()*.18),5,col,i,fade)}ring(at(b.x,b.y+S*.65),S*(.3+t*1.5),col,4,fade,.28);break}
 case 'metal':{arc(b,S*.75,angle-1+t*2,'#dce7ee',12,fade);for(let i=0;i<22;i++){let z=R()*TAU;line([b,at(b.x+Math.cos(z)*S*t,b.y+Math.sin(z)*S*t)],i%2?'#ffe9b0':'#b9d1e8',1.6,1-t)}break}
 case 'spirit':{for(let i=0;i<5;i++){let z=i*TAU/5+t*TAU;glow(at(b.x+Math.cos(z)*S*.5,b.y+Math.sin(z)*S*.7),S*.24,col,fade)}poly(b,S*.72,5,'#e2cbff',t*2,fade);break}
 case 'thread':{for(let i=0;i<8;i++){let q=at(b.x+(i-3.5)*S*.2,b.y+(i%2?1:-1)*S*.8);line([a,q],col,1.5,fade);line([q,at(b.x-(i-3.5)*S*.2,b.y-(i%2?1:-1)*S*.8)],'#fff0fa',1,fade)}break}
 default:star(target,S*.5);
 }
 if(p.weapon){poly(a,S*.42,4,'#ffd688',Math.PI/4,fade);star(at(a.x,a.y-S*.75),S*.18,'#ffde84')}
}
let active=null;
export function cancelFX(){if(active){active.stop();active=null}}
const center=e=>{const r=e.getBoundingClientRect();return at(r.left+r.width*.5,r.top+r.height*.43)};
export function animate(e,actor,target,p,{speed=1,motion=true,extraTargets=[]}={}){
 cancelFX();if(!motion||!target||!globalThis.document)return;
 const a=center(actor||target),b=center(target), duration=Math.max(100,p.duration/Math.max(1,speed));
 const c=document.createElement('canvas');c.className='fx50-canvas';c.setAttribute('aria-hidden','true');
 const ratio=Math.min(2,window.devicePixelRatio||1);c.width=innerWidth*ratio;c.height=innerHeight*ratio;c.style.width=innerWidth+'px';c.style.height=innerHeight+'px';document.body.append(c);
 const ctx=c.getContext('2d');if(!ctx){c.remove();return}ctx.scale(ratio,ratio);
 let raf=0,done=false;const marks=[];const animations=[];
 function label(el,text,cls){if(!el)return;el.classList.add(cls);const q=document.createElement('span');q.className='fx50-role '+cls;q.textContent=text;el.append(q);marks.push([el,cls,q])}
 label(actor,'LANCEUR','fx50-source');
 if(actor!==target)label(target,['heal','shield','buff','transfer','cleanse','revive','team'].includes(p.family)?'ALLIÉ':'CIBLE','fx50-target');
 if(p.weapon&&actor){const q=document.createElement('span');q.className='fx50-gear';q.textContent=p.weaponName||'Équipement';actor.append(q);marks.push([actor,'fx50-equipment',q]);actor.classList.add('fx50-equipment')}
 const pos=['heal','shield','buff','transfer','cleanse','revive','team','haste','stealth','mark','time','control','silence','freeze','gravity','poison','dot','fire','bleed','eclipse','aura','boss','low','ko','combat'];
 function move(el,frames,d=duration){if(el?.animate){try{animations.push(el.animate(frames,{duration:d,easing:'ease-in-out',fill:'none'}))}catch{}}}
 const dx=(b.x-a.x)*.54,dy=(b.y-a.y)*.45;
 const tr=(x,y,k=1,rot=0)=>`translate(${dx*x}px,${dy*y}px) scale(${k}) rotate(${rot}deg)`;
 const seq=(...values)=>values.map(([transform,offset])=>({transform,offset}));
 const choreography={
  punch:seq(['none',0],[tr(-.10,-.1,.96),.16],[tr(.86,.8,1.08),.38],['none',1]),
  kick:seq(['none',0],[tr(-.08,-.2,.98,-6),.2],[tr(.95,.65,1.07,9),.43],[tr(.35,.25,1.03,-4),.62],['none',1]),
  uppercut:seq(['none',0],[tr(.06,.3,.92,3),.20],[`translate(${dx*.9}px,${dy*.5-34}px) scale(1.13)`,.48],['none',1]),
  rush:seq(['none',0],[tr(-.2,-.12,.93),.16],[tr(1,1,1.13),.30],[tr(.85,.85,1.06),.58],['none',1]),
  sweep:seq(['none',0],[`translate(${dx*.12}px,15px) scale(.96)`,.25],[`translate(${dx*.83}px,${dy*.4+16}px) rotate(-8deg)`,.46],['none',1]),
  heavy:seq(['none',0],[`translate(${-dx*.08}px,-22px) scale(1.12)`,.25],[`translate(${dx*.87}px,${dy*.7+19}px) scale(1.19)`,.48],[tr(.42,.4,1.04),.67],['none',1]),
  slash:seq(['none',0],[tr(-.11,-.1,.99,-6),.14],[tr(1,1,1.08,8),.39],[tr(.9,.9,1.02,-4),.54],['none',1]),
  multi:seq(['none',0],[tr(.66,.65,1.05),.26],[tr(.40,.4,.99),.40],[tr(.94,.9,1.12),.55],['none',1]),
  counter:seq(['none',0],[tr(-.18,-.2,.95),.22],[tr(.95,.95,1.13),.44],['none',1]),
  execute:seq(['none',0],[tr(-.11,-.1,1.08),.28],[tr(1,1,1.18),.48],[tr(1.1,1.1,1.03),.65],['none',1]),
  metal:seq(['none',0],[tr(-.1,-.1,1.05,-5),.22],[tr(.94,.9,1.11,4),.45],['none',1]),
  projectile:seq(['none',0],[tr(.03,.04,1.02),.18],[tr(-.14,-.12,.97),.33],['none',1]),
  beam:seq(['none',0],[tr(-.05,-.05,1.08),.26],[tr(.08,.08,1.1),.42],[tr(-.025,-.025,1.04),.78],['none',1]),
  aura:seq(['none',0],['scale(1.06) translateY(-10px)',.42],['scale(1.02)',.76],['none',1]),
  gravity:seq(['none',0],['scale(1.025)',.3],['scale(.96)',.65],['none',1])
 };
 if(actor&&actor!==target&&choreography[p.family])move(actor,choreography[p.family]);
 else if(actor)move(actor,[{filter:'brightness(1)'},{filter:'brightness(1.55)',offset:.27},{filter:'brightness(1)'}]);
 if(p.family==='ko'){target.classList.add('fx50-dying');marks.push([target,'fx50-dying',null]);}if(p.family==='ko')move(target,[{opacity:1,transform:'none',filter:'brightness(1.8)'},{opacity:.4,transform:'translateY(17px) rotate(4deg) scale(.92)',offset:.65},{opacity:.45,filter:'grayscale(1)',transform:'none'}]);
 else if(p.family==='dodge')move(actor,[{transform:'none'},{transform:'translateX(-28px) skewX(-7deg)',offset:.35},{transform:'none'}]);
 else if(p.family==='uppercut')move(target,[{transform:'none'},{transform:'translateY(-28px) rotate(4deg)',filter:'brightness(1.7)',offset:.49},{transform:'none'}]);
 else if(p.family==='sweep')move(target,[{transform:'none'},{transform:'translateY(12px) rotate(-6deg)',filter:'brightness(1.45)',offset:.52},{transform:'none'}]);
 else if(!pos.includes(p.family)||Number(e.damage)>0)move(target,[{transform:'none'},{transform:`translateX(${b.x>a.x?10:-10}px)`,filter:'brightness(1.7)',offset:.45},{transform:'none'}]);
 else if(p.family==='revive')move(target,[{opacity:.3,transform:'scale(.93)'},{opacity:1,filter:'brightness(1.6)',offset:.6},{opacity:1,transform:'none'}]);
 const field=target.closest('.battlefield,.lab-arena');
 if(field&&p.heavy){field.classList.add('fx50-impact');marks.push([field,'fx50-impact',null])}
 if(field&&['wind','water','fire','lightning','earth','gravity','freeze','blast'].includes(p.family)){const cl='fx50-env-'+p.family;field.classList.add(cl);marks.push([field,cl,null]);}
 const others=extraTargets.filter(el=>el&&el!==target&&el.isConnected).map(el=>{label(el,'ALLIÉ','fx50-target');return center(el)});
 const start=performance.now();
 function stop(){if(done)return;done=true;cancelAnimationFrame(raf);c.remove();for(const [el,cl,q] of marks){el.classList.remove(cl);q?.remove()}for(const x of animations)x.cancel();if(active?.stop===stop)active=null}
 active={stop};
 function frame(now){if(!target.isConnected){stop();return}const t=clamp((now-start)/duration);ctx.clearRect(0,0,innerWidth,innerHeight);const scale=Math.min(1.6,Math.max(.7,target.getBoundingClientRect().width/125))*(1+p.rank*.025);drawFrame(ctx,p,a,b,t,scale);for(const q of others)drawFrame(ctx,p,a,q,t,scale*.75);if(t<1)raf=requestAnimationFrame(frame);else stop()}
 raf=requestAnimationFrame(frame);
}
export function atmosphere(act=0){const n=((act%6)+6)%6,types=['petal','sand','rain','mote','ember','storm'];return `<div class="env50 env50-${types[n]}" aria-hidden="true"><div class="env50-fog"></div><div class="env50-light"></div>${Array.from({length:n===2||n===5?44:28},(_,i)=>`<i style="--x:${(i*37+7)%100}%;--y:${(i*23+19)%100}%;--delay:-${i*.37}s;--dur:${3+i%5}s;--s:${3+i%5}px"></i>`).join('')}</div>`}
export function stateEffects(el,f){if(!el)return;el.classList.toggle('fx50-shielded',f.alive&&f.shield>0);el.classList.toggle('fx50-wounded',f.alive&&f.hp/f.maxHp<=.25);const types=(f.statuses||[]).map(s=>s.type);for(const [n,rx] of [['poison',/dot|poison/],['bleed',/bleed/],['slow',/slow/],['fast',/haste/],['silenced',/silence/],['buffed',/rally|inspire/],['curse',/torment|weaken/],['mark',/mark/]])el.classList.toggle('fx50-'+n,f.alive&&types.some(x=>rx.test(x)))}
