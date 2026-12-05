/* KI ARENA / Card architecture III. A single SVG renderer with independent layouts and materials. */
(function(root){'use strict';
const rarities=[['common','Commune','#a8abb1'],['uncommon','Peu commune','#6bb994'],['rare','Rare','#58a8ff'],['super_rare','Super rare','#ae83ff'],['epic','Épique','#f13d50'],['legendary','Légendaire','#e9bb60'],['divine','Divine','#f3e8ce']].map(([id,label,color],i)=>({id,label,color,level:i+1}));
const finishes=[{id:'black',label:'Noire'},{id:'white',label:'Blanche'},{id:'special',label:'Spéciale'}];
const styles=[{id:"cinema",label:"Cinema / 04",desc:"Sept architectures, trois matières."}];
const E=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const iconPaths={heart:'M12 21S2 14 2 7.5C2 1 10 1 12 6C14 1 22 1 22 7.5C22 14 12 21 12 21Z',sword:'M4 20L20 4L21 3L21 9L10 20M3 15L9 21M3 22L8 17',bolt:'M13 1L3 14H11L10 23L21 9H13Z',shield:'M12 2L22 6V12Q22 19 12 23Q2 19 2 12V6Z',plus:'M12 4V20M4 12H20',star:'M12 1L15 9L23 12L15 15L12 23L9 15L1 12L9 9Z',target:'M12 2A10 10 0 1 0 12 22A10 10 0 1 0 12 2M12 7A5 5 0 1 0 12 17A5 5 0 1 0 12 7',wave:'M2 12Q7 3 12 12T22 12M2 18Q7 9 12 18T22 18',flame:'M12 1Q22 11 20 17Q18 24 11 23Q1 21 5 12L10 6L10 14Z',loop:'M21 7V2L16 7H21M3 17V22L8 17H3M21 7Q12 -1 5 7M3 17Q12 25 19 17'};
const statIcon=l=>/palier|tier/i.test(l)?'target':/effets?/i.test(l)?'star':/pv|vie|hp/i.test(l)?'heart':/atq|atk|attaque|dégât/i.test(l)?'sword':/vit|speed/i.test(l)?'bolt':/def|armur|résist/i.test(l)?'shield':/soin/i.test(l)?'plus':'star';
const effectIcon=l=>/soin|heal/i.test(l)?'plus':/protec|bouclier|garde/i.test(l)?'shield':/ripost|contre/i.test(l)?'loop':/énergie|talent|ki/i.test(l)?'bolt':/fracture|impact/i.test(l)?'sword':/feu|brûl/i.test(l)?'flame':'star';
const sym=(kind,x,y,size,c='#fff')=>`<g transform="translate(${x} ${y}) scale(${size/24})" fill="none" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="${iconPaths[kind]||iconPaths.star}"/></g>`;

let serial=0;
const RANKS=['I','II','III','IV','V','VI','VII'];
const MATERIALS={
 black:{base:'#101217',edge:'#333b48',light:'#74808d',ink:'#f3f1eb',muted:'#b2bac4',panel:'#171d25'},
 white:{base:'#f4eee0',edge:'#b1a99c',light:'#fffdf7',ink:'#20242d',muted:'#514d48',panel:'#e5ded0'},
 special:{base:'#38220e',edge:'#bd8035',light:'#ffdf87',ink:'#fff2d5',muted:'#efc982',panel:'#4a2d15'}
};
const composition=[
 {x:23,y:65,w:274,h:218,clip:'M23 65H297V283H23Z',font:'Arial,sans-serif',weight:700,spacing:0,cap:24},
 {x:16,y:42,w:288,h:282,clip:'M16 42H278L304 68V324H16Z',font:'Trebuchet MS,sans-serif',weight:800,spacing:1.6,cap:24},
 {x:10,y:15,w:300,h:347,clip:'M10 15H310V310L250 362H10Z',font:'Impact,Arial Narrow,sans-serif',weight:900,spacing:1.3,cap:30},
 {x:5,y:5,w:310,h:405,clip:'M5 5H315V410H5Z',font:'Georgia,serif',weight:700,spacing:.1,cap:29},
 {x:0,y:0,w:320,h:460,clip:'M0 0H320V460H0Z',font:'Arial Black,Arial,sans-serif',weight:900,spacing:1,cap:32},
 {x:0,y:0,w:320,h:460,clip:'M0 0H320V460H0Z',font:'Georgia,serif',weight:400,spacing:2.4,cap:34},
 {x:0,y:0,w:320,h:460,clip:'M0 0H320V460H0Z',font:'Impact,Arial Black,sans-serif',weight:900,spacing:3.2,cap:39}
];
function render(card,opts={}){
 const rank=Math.max(0,rarities.findIndex(x=>x.id===(opts.rarity||card.rarity))),r=rarities[rank],f=opts.finish==='gold'?'special':MATERIALS[opts.finish]?opts.finish:'black',m=MATERIALS[f],id='c4_'+(++serial),l=composition[rank],edge=r.color;
 const image=String(card.image||''),safe=/^(?:data:image\/(?:png|jpeg|webp);base64,|https?:\/\/|(?:\.\.?\/)?assets\/)/i.test(image)?image:'';
 const stats=(card.stats||[]).slice(0,4),effects=(card.effects||[]).map(e=>typeof e==='string'?e:e.label||e.name).filter(Boolean);
 const shape=`<path d="${l.clip}" fill="none" stroke="${edge}" stroke-width="${rank<2?3:2}"/>`;
 const name=String(card.name||''),sub=String(card.subtitle||''),nameY=[316,355,392,420,406,409,403][rank],size=Math.min(l.cap,Math.max(9,278/(name.length*.66+1)+(rank>4?1:0)));
 const isFull=rank>=3, statColors={heart:'#ef6474',sword:'#efb46b',bolt:'#71dbe9',shield:'#91b8ff',star:'#e9c977',plus:'#8ed5ac'};
 function stat(st,cx,cy,mode,j){
 const ic=statIcon(st.label),color=statColors[ic]||edge,val=E(st.value),n=String(st.value).length,fill=f==='white'?m.ink:'#fff9ed',ico=f==='white'?({heart:'#a7243e',sword:'#94500a',bolt:'#146c83',shield:'#305a9b',star:'#8a5c0b'}[ic]||m.ink):color;
 let box='',sx=cx-9,sy=cy-26,tx=cx,ty=cy+12,anchor='middle',numSize=n>4?20:rank<2?24:29;
 if(mode==='bar'){box=`<rect x="${cx-32}" y="${cy-27}" width="64" height="56" rx="4" fill="${m.panel}" stroke="${m.edge}"/><path d="M${cx-26} ${cy+23}h52" stroke="${edge}" stroke-width="2"/>`;if(f!=='white'){} }
 if(mode==='rail'){box=`<path d="M${cx-35} ${cy-18}h70v37h-70Z" fill="${m.panel}" stroke="${edge}"/><path d="M${cx-35} ${cy-18}v37" stroke="${edge}" stroke-width="4"/>`;sx=cx-28;sy=cy-10;tx=cx+9;ty=cy+8;numSize=n>4?16:23;}
 if(mode==='cut'){box=`<path d="M${cx-35} ${cy-27}h70l-9 53h-70Z" fill="${m.panel}" stroke="${edge}" stroke-width="1.5"/>`;sx=cx-10;sy=cy-24;ty=cy+19;}
 if(mode==='side'){box=`<path d="M${cx-27} ${cy-28}h54v56h-54Z" fill="#12151d" fill-opacity=".92"/><path d="M${cx-27} ${cy-28}v56" stroke="${color}" stroke-width="3"/>`;numSize=n>4?16:23;}
 if(mode==='medal'){box=`<path d="M${cx} ${cy-32}l33 18v30l-33 18-33-18v-30Z" fill="#141019" fill-opacity=".9" stroke="${edge}" stroke-width="2"/>`;ty=cy+19;}
 if(mode==='crest'){box=`<path d="M${cx-37} ${cy-24}Q${cx} ${cy-36} ${cx+37} ${cy-24}l-9 48h-56Z" fill="#11151d" fill-opacity=".88" stroke="${m.light}" stroke-width="1.6"/><path d="M${cx-26} ${cy+26}h52" stroke="${color}" stroke-width="2"/>`;ty=cy+17;numSize=n>4?17:28;}
 if(mode==='float'){box=`<path d="M${cx-30} ${cy-31}H${cx+30}M${cx-29} ${cy+22}H${cx+29}" stroke="${m.light}" stroke-width="1.5"/><rect x="${cx-34}" y="${cy-30}" width="68" height="53" rx="2" fill="#0b1019" fill-opacity=".76"/>`;ty=cy+18;numSize=n>4?18:32;}
 if(rank>=3&&f!=='black'){box=box.replace(/#12151d|#141019|#11151d|#0b1019/g,f==='white'?'#f4eee0':'#38220e');}
 return `<g aria-label="${E(st.label)} ${val}"><title>${E(st.label)} : ${val}</title>${box}${sym(ic,sx,sy,19,ico)}<text x="${tx}" y="${ty}" text-anchor="${anchor}" fill="${fill}" font-family="${rank>=4?'Impact,Arial Black,sans-serif':'Arial,sans-serif'}" font-size="${numSize}" font-weight="800">${val}</text></g>`;
 }
 let statsMarkup='';const n=stats.length;
 for(let j=0;j<n;j++){let cx=160+(j-(n-1)/2)*75,cy=[378,303,337,0,335,69,340][rank],mode=['bar','rail','cut','side','medal','crest','float'][rank];if(rank===3){cx=39;cy=116+j*64;}if(rank===6){cy=j%2?354:329;}statsMarkup+=stat(stats[j],cx,cy,mode,j);}
 const visible=effects.slice(0,6);let em='';for(let j=0;j<visible.length;j++){let cx=160+(j-(visible.length-1)/2)*24,cy=[435,437,440,450,448,447,449][rank];em+=`<g><title>${E(visible[j])}</title>${sym(effectIcon(visible[j]),cx-7,cy-7,14,rank<3?m.ink:'#fff3df')}</g>`;}
 // Different physical material silhouettes, even for full-art cards.
 const t=[15,13,11,9,7,5,3][rank];
 let finishFrame=f==='black'?`<rect x="${t/2}" y="${t/2}" width="${320-t}" height="${460-t}" rx="10" fill="none" stroke="#11141a" stroke-width="${t}"/><path d="M8 91V8H91M229 452H312V369" fill="none" stroke="#87929f" stroke-opacity=".65" stroke-width="2"/>`:f==='white'?`<rect x="${t/2}" y="${t/2}" width="${320-t}" height="${460-t}" rx="10" fill="none" stroke="#f4eee1" stroke-width="${t}"/><path d="M0 0H68L0 68ZM320 460H252L320 392Z" fill="#f3eddf"/><path d="M0 78L78 0M242 460L320 382" stroke="#bcb4a6" stroke-width="2"/>`:`<rect x="${t/2}" y="${t/2}" width="${320-t}" height="${460-t}" rx="10" fill="none" stroke="url(#${id}metal)" stroke-width="${t+2}"/><path d="M0 0H75L0 75ZM320 460H245L320 385Z" fill="url(#${id}metal)"/><path d="M8 94V8H94M226 452H312V366" fill="none" stroke="#ffdc84" stroke-width="2"/>`;
 let decor='',plate='';
 if(rank===0){plate=`<rect y="286" width="320" height="174" fill="${m.base}"/><path d="M23 338H297" stroke="${m.edge}"/>`;decor=`<rect x="17" y="58" width="286" height="230" rx="2" fill="none" stroke="${m.edge}" stroke-width="5"/>`;}
 if(rank===1){plate=`<path d="M0 330H320V460H0Z" fill="${m.base}"/><path d="M16 377H304" stroke="${m.edge}"/>`;decor=`<path d="M16 42H278L304 68V324H16Z" fill="none" stroke="${edge}" stroke-width="3"/><path d="M278 42v26h26" fill="none" stroke="${m.light}" stroke-width="2"/>`;}
 if(rank===2){plate=`<path d="M0 371L320 312V460H0Z" fill="${m.base}"/><path d="M0 371L320 312" stroke="${edge}" stroke-width="4"/>`;decor=`<path d="M0 15H75L0 90ZM320 282V340L262 340Z" fill="${edge}" opacity=".68"/>`;}
 if(rank===3){plate=`<path d="M0 460V389Q160 365 320 389V460Z" fill="#11151c" fill-opacity=".87" stroke="${edge}"/>`;decor=`<path d="M5 110V5H110M210 5H315V110M5 330V455H110M210 455H315V330" fill="none" stroke="${edge}" stroke-width="3"/><path d="M14 109V14H109M211 14H306V109" fill="none" stroke="${edge}" stroke-width=".8"/>`;}
 if(rank===4){plate=`<path d="M0 460V378L320 399V460Z" fill="#130f17" fill-opacity=".9"/><path d="M0 378L320 399" stroke="${edge}" stroke-width="3"/>`;decor=`<path d="M0 0H95L0 142ZM320 0V115L260 0Z" fill="${edge}" opacity=".24"/><path d="M5 141L92 5M225 455L315 311" stroke="${edge}" stroke-width="4"/>`;}
 if(rank===5){decor=`<ellipse cx="160" cy="210" rx="149" ry="192" fill="none" stroke="${edge}" stroke-width="1.8" opacity=".8"/><ellipse cx="160" cy="210" rx="141" ry="181" fill="none" stroke="${m.light}" stroke-width=".8" stroke-dasharray="3 7"/><path d="M8 194Q40 52 160 25Q280 52 312 194" fill="none" stroke="${edge}" stroke-width="2.6"/>`;}
 if(rank===6){decor=`<path d="M0 146Q74 2 160 39Q246 2 320 146M0 178Q72 22 160 56Q248 22 320 178" stroke="${m.light}" fill="none" stroke-width="2"/><path d="M0 262L44 212L16 287L65 243M320 262L276 212L304 287L255 243" stroke="${edge}" stroke-width="3" fill="none"/><circle cx="160" cy="165" r="118" fill="none" stroke="${edge}" opacity=".35" stroke-width="1"/>`;}
 // Rank itself is encoded by a graduated set of engraved marks, color, and Roman numeral.
 let marks='';for(let j=0;j<=rank;j++)marks+=`<path d="M${139+j*7-(rank*3.5)} 33l3 -4 3 4-3 4Z" fill="${edge}"/>`;
 let emblem=`<g><title>${r.label} · ${f}</title><path d="M130 0H190V25L160 43L130 25Z" fill="${f==='white'?'#f3eddf':f==='special'?'#3b250e':'#10131c'}" stroke="${edge}" stroke-width="${rank>=4?2:1.4}"/><text x="160" y="22" text-anchor="middle" fill="${f==='white'?'#22252c':edge}" font-size="${rank>=5?20:15}" font-family="${l.font}" font-weight="900">${RANKS[rank]}</text>${marks}</g>`;
 const title=`<g text-anchor="middle" fill="${rank<3?m.ink:'#fff9ec'}"><text x="160" y="${nameY}" font-family="${l.font}" font-size="${size}" font-weight="${l.weight}" letter-spacing="${l.spacing}" ${rank===4||rank===6?'font-style="italic"':''}>${E(rank===1||rank===4||rank===6?name.toUpperCase():name)}</text>${sub?`<text x="160" y="${nameY+17}" font-family="Arial,sans-serif" font-size="${Math.min(11,260/(sub.length*.58))}" letter-spacing="${rank>=5?2:0.65}" fill="${rank<3?m.muted:'#e3d6c6'}">${E(sub)}</text>`:''}</g>`;
 return `<article class="ka-card ka-r${rank+1} ka-${f} ka-cinema" data-rarity="${r.id}" data-finish="${f}" aria-label="${E(name)} · ${r.label} · ${f}"><svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 320 460" width="320" height="460" font-family="Arial,sans-serif"><defs><clipPath id="${id}outer"><rect width="320" height="460" rx="11"/></clipPath><clipPath id="${id}art"><path d="${l.clip}"/></clipPath><linearGradient id="${id}metal" x1="0" y1="0" x2="1" y2="1"><stop stop-color="${m.light}"/><stop offset=".25" stop-color="${m.base}"/><stop offset=".55" stop-color="${m.edge}"/><stop offset=".8" stop-color="${m.light}"/><stop offset="1" stop-color="${m.base}"/></linearGradient><linearGradient id="${id}shade" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#090b11" stop-opacity=".16"/><stop offset=".52" stop-color="#090b11" stop-opacity="0"/><stop offset="1" stop-color="#090b11" stop-opacity=".97"/></linearGradient></defs><g clip-path="url(#${id}outer)"><rect width="320" height="460" fill="${m.base}"/>${safe?`<image x="${l.x}" y="${l.y}" width="${l.w}" height="${l.h}" preserveAspectRatio="xMidYMin slice" clip-path="url(#${id}art)" href="${E(safe)}" xlink:href="${E(safe)}"/>`:`<path d="${l.clip}" fill="${m.panel}"/>`}${isFull?`<rect width="320" height="460" fill="url(#${id}shade)"/>`:shape}${plate}${decor}${finishFrame}<rect x="${t+1}" y="${t+1}" width="${318-2*t}" height="${458-2*t}" rx="7" fill="none" stroke="${edge}" stroke-width="${rank<3?2:rank<5?2.5:1.2}" opacity=".9"/>${emblem}${statsMarkup}${title}${em}</g></svg></article>`;
}
const api={rarities,finishes,styles,render};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.KiCard=api;
})(typeof globalThis!=='undefined'?globalThis:this);
