data-page="run"'):''}</footer></div>${modal?modalMarkup():''}${reveal?revealMarkup():''}<div class="fx-layer" aria-hidden="true"></div>`}
const brand=()=>`<div class="brand"><img src="assets/v36/ki-arena-wordmark.png" alt="KI ARENA"><span>LES MONDES SE RENCONTRENT. LES LÉGENDES S’ÉVEILLENT.</span></div>`;
const heading=(title,desc='',back=false)=>`<div class="heading"><div>${back?small('‹ Retour','back'):''}<span class="eyebrow">KI ARENA · ${esc(E.NAMES[S.world])}</span><h1>${title}</h1>${desc?`<p>${desc}</p>`:''}</div></div>`;
function home(){return `${brand()}<section class="home-hero" style