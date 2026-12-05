# -*- coding: utf-8 -*-
"""Fix Jouer/Reprendre, remove difficulty, rewards heal|relic, mystery, cards, worlds CTA, collection gallery."""
from __future__ import annotations
import re
from pathlib import Path

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
V28 = Path(r"C:\Users\User\Downloads\KI_ARENA_V28_EXTRACT\KI_ARENA_V28")
app_p = V44 / "src/v40/app.js"
eng_p = V44 / "src/v40/engine.js"
css_p = V44 / "src/v44/cards.css"
cards_p = V44 / "src/v21/cards.js"

app = app_p.read_text(encoding="utf-8")
eng = eng_p.read_text(encoding="utf-8")
css = css_p.read_text(encoding="utf-8")
changes = []

def arepl(old, new, label, count=1):
    global app
    if old not in app:
        print("MISS app", label)
        return False
    app = app.replace(old, new, count)
    changes.append(label)
    print("OK", label)
    return True

def erepl(old, new, label, count=1):
    global eng
    if old not in eng:
        print("MISS eng", label)
        return False
    eng = eng.replace(old, new, count)
    changes.append(label)
    print("OK", label)
    return True

# ========== 1) HOME: Jouer + Reprendre same style ==========
arepl(
    """<div class="actions">${button('Jouer','page','data-page="modes"','primary play-xl')}${R()&&R().phase!=='end'?button('Reprendre','page','data-page="run"','outline'):''}</div>""",
    """<div class="actions dual-cta">${button('Jouer','page','data-page="modes"','primary play-xl')}${R()&&R().phase!=='end'?button('Reprendre','page','data-page="run"','primary play-xl play-alt'):button('Nouvelle aventure','page','data-page="setup"','primary play-xl play-alt')}</div>""",
    "home dual CTA same style",
)

# ========== 2) SETUP: no difficulty; Nouvelle aventure + Reprendre ==========
NEW_SETUP = r"""function setup(){return `${brand()}${heading('Prépare ton expédition','Choisis un ou plusieurs mondes, puis pars à l’aventure.',true)}<div class="setup-layout"><div class="world-grid">${E.WORLDS.map(w=>`<label class="setup-world ${S.worlds.includes(w)?'selected':''}" style="--art:url('assets/v43/worlds/${w}.webp')"><input type="checkbox" data-world-check="${w}" ${S.worlds.includes(w)?'checked':''}><span></span><b>${E.NAMES[w]}</b><small>${E.catalog([w]).N} formes</small></label>`).join('')}</div><aside class="panel setup-panel sticky-cta"><span class="eyebrow">UNE RUN, TON HISTOIRE</span><h2>L’aventure t’attend.</h2><p>5 alliés et 2 armes au départ. Les K.O. sont définitifs ; les survivants gagnent de l’expérience.</p><div class="actions dual-cta center">${button('Nouvelle aventure','new-run','','primary play-xl')}${R()&&R().phase!=='end'?button('Reprendre','page','data-page="run"','primary play-xl play-alt'):''}</div></aside></div>`}"""

m = re.search(r"function setup\(\)\{[\s\S]*?\nfunction ", app)
if m:
    app = app[: m.start()] + NEW_SETUP + "\n" + app[m.end() - len("\nfunction ") :]
    # fix - the end marker consumed "\nfunction "
    # Actually m.end()-len includes start of next function - let's do cleaner
print("setup replaced via regex?", "sticky-cta" in app)

# Redo setup more carefully
i = app.find("function setup(")
j = app.find("\nfunction ", i + 1)
if i >= 0 and j > i:
    app = app[:i] + NEW_SETUP + "\n" + app[j:]
    changes.append("setup no difficulty dual CTA")
    print("OK setup rewritten")

# ========== 3) WORLDS: Jouer visible without scroll (sticky panel on top of detail) ==========
arepl(
    """<aside class="world-detail panel"><img class="world-landscape" src="${bg()}" alt="Paysage ${E.NAMES[S.world]}"><div class="world-description"><h2>${E.NAMES[S.world]}</h2><p>${{DB:'Dépasse tes limites, du premier tournoi aux frontières du divin.',HXH:'Le Nen, la stratégie et l’inconnu : chaque rencontre compte.',NARUTO:'La voie du ninja est faite de volonté et de liens.',ONEPIECE:'Prends le large et rassemble un équipage de légende.',JOJO:'Une volonté traverse les générations. Fais résonner ton Stand.',BERSERK:'Avance malgré les ténèbres et forge ton propre destin.'}[S.world]}</p><div class="facts"><span>${icon('profile')} Personnages et formes <b>${c.N}</b></span><span>${icon('collection')} Équipements et reliques <b>${c.items.length+c.relics.length}</b></span><span>${icon('modes')} Activités jouables <b>13</b></span></div>${button('Jouer','page','data-page="modes"','primary play-xl')}</div></aside>""",
    """<aside class="world-detail panel sticky-cta"><div class="world-description"><h2>${E.NAMES[S.world]}</h2><div class="actions dual-cta center">${button('Jouer','page','data-page="modes"','primary play-xl')}${R()&&R().phase!=='end'?button('Reprendre','page','data-page="run"','primary play-xl play-alt'):button('Nouvelle aventure','page','data-page="setup"','primary play-xl play-alt')}</div><p>${{DB:'Dépasse tes limites, du premier tournoi aux frontières du divin.',HXH:'Le Nen, la stratégie et l’inconnu : chaque rencontre compte.',NARUTO:'La voie du ninja est faite de volonté et de liens.',ONEPIECE:'Prends le large et rassemble un équipage de légende.',JOJO:'Une volonté traverse les générations. Fais résonner ton Stand.',BERSERK:'Avance malgré les ténèbres et forge ton propre destin.'}[S.world]}</p><img class="world-landscape" src="${bg()}" alt="Paysage ${E.NAMES[S.world]}"><div class="facts"><span>${icon('profile')} Personnages et formes <b>${c.N}</b></span><span>${icon('collection')} Équipements et reliques <b>${c.items.length+c.relics.length}</b></span></div></div></aside>""",
    "worlds Jouer first no scroll",
)

# ========== 4) new-run: allow new adventure without forcing end ==========
arepl(
    """if(a==='new-run'){if(R()&&R().phase!=='end'){modal={type:'settings'};toast('Une aventure est déjà en cours. Termine-la ou reprends-la avant un nouveau départ.');render();return}S.run=E.createRun(S.worlds,{seed:S.settings.seeded?S.settings.seed:undefined,mode:S.settings.difficulty});selected=0;navigate('run');return}""",
    """if(a==='new-run'){S.run=E.createRun(S.worlds,{seed:S.settings.seeded?S.settings.seed:undefined,mode:S.settings.difficulty||'adventure'});selected=0;navigate('run');return}""",
    "new-run never blocks",
)

# modes: if solo and run exists, still go to setup with choice
# start-mode solo already goes to setup - good

# ========== 5) ENGINE rewards: relic stage = heal OR relic; gold by default ==========
erepl(
    """if(kind==='relic'){const relic=take(r,c.relics.filter(x=>!r.relics.includes(x.id)&&x.tier<=Math.min(4,1+r.act+(r.node?.kind==='boss'?1:0))));return [{type:'heal',amount:.35,token:uid()},...(relic?[{type:'relic',id:relic.id,token:uid()}]:[]),{type:'coins',amount:45,token:uid()}]}""",
    """if(kind==='relic'){const relic=take(r,c.relics.filter(x=>!r.relics.includes(x.id)&&x.tier<=Math.min(4,1+r.act+(r.node?.kind==='boss'?1:0))));r.coins+=45;return [{type:'heal',amount:.35,token:uid()},...(relic?[{type:'relic',id:relic.id,token:uid()}]:[{type:'heal',amount:.55,token:uid()}])]}""",
    "reward heal|relic gold default",
)

# ========== 6) Mystery card — V28 a-mystery validated design ==========
NEW_MYSTERY = """if(hidden)return `<div class=\"v44-card-shell a-mystery v28-mystery ${cls}\" data-face=\"v28-mystery\" role=\"img\" aria-label=\"Proposition mystère\"><div class=\"v14-mystery-orbit\" aria-hidden=\"true\"><span>?</span></div><small>UN DESTIN INCONNU</small><h2 class=\"mystery-title\">Le choix du mystère</h2><p class=\"mystery-text\">Il attend ta décision pour se révéler.</p></div>`;"""
m = re.search(r"if\(hidden\)return `[\s\S]*?`;", app)
if m and "mystery" in m.group(0).lower():
    app = app[: m.start()] + NEW_MYSTERY + app[m.end() :]
    changes.append("mystery v28 validated")
    print("OK mystery rewritten")
else:
    print("MISS mystery rewrite")

# ========== 7) showReveal — center portrait ==========
# find showReveal / revealMarkup
i = app.find("function revealMarkup")
if i < 0:
    i = app.find("revealMarkup=")
j = app.find("\nfunction ", i + 1) if i >= 0 else -1
if i >= 0:
    chunk = app[i:j]
    (V44 / "data/REPORTS_V44/_reveal_now.js").write_text(chunk, encoding="utf-8")
    print("reveal len", len(chunk))

# ========== 8) Collection = true design gallery (atelier accessible + all finishes examples clickable) ==========
# Ensure atelier page reachable from collection
if "data-page=\"atelier\"" not in app.split("function collection(")[1][:3000]:
    # inject gallery strip at start of collection
    old_col_head = "function collection(){"
    # find return of collection
    ci = app.find("function collection(")
    # look for heading Collection
    needle = "heading('Collection / Inventaire'"
    # alternate apostrophe
    for n in ["heading('Collection / Inventaire'", "heading(\"Collection / Inventaire\""]:
        if n in app:
            needle = n
            break
    # Add button to design gallery after collection heading area - patch after brand in collection
    pass

# Replace atelier to be a proper clickable gallery
NEW_ATELIER = """function atelier(){const heroes=E.catalog([S.world]).heroes;const samples=E.RARITIES.map(r=>heroes.find(h=>(h.rarity7||h.rarity)===r)||heroes[0]).filter(Boolean);const gear=E.catalog([S.world]).items.slice(0,6);return `${brand()}${heading('Collection des designs','Exemples cliquables · 7 raretés · 3 finitions · armes & bonus.','page','data-page=\"collection\"')}<div class=\"design-gallery\"><h2>Personnages</h2><div class=\"atelier-grid\">${samples.flatMap(h=>['black','white','gold'].map(f=>`<button class=\"design-tile panel\" data-action=\"inspect\" data-id=\"${esc(h.id)}\" data-finish=\"${f}\"><span class=\"eyebrow\">${E.LABELS[h.rarity7||h.rarity]} · ${f==='white'?'Blanche':f==='gold'?'Dorée':'Noire'}</span>${card(h,{finish:f,inspect:false})}</button>`)).join('')}</div><h2>Équipements & bonus</h2><div class=\"atelier-grid gear-gallery\">${gear.flatMap(g=>['black','white','gold'].map(f=>`<button class=\"design-tile panel\" data-action=\"inspect\" data-id=\"${esc(g.id)}\" data-finish=\"${f}\"><span class=\"eyebrow\">${esc(g.name)} · ${f==='gold'?'Dorée':f==='white'?'Blanche':'Noire'}</span>${card(g,{finish:f,inspect:false})}</button>`)).join('')}</div></div>`}"""

# Fix heading call - heading() signature is (title,desc,back=false) not with page
NEW_ATELIER = """function atelier(){const heroes=E.catalog([S.world]).heroes;const samples=E.RARITIES.map(r=>heroes.find(h=>(h.rarity7||h.rarity)===r)||heroes[0]).filter(Boolean);const gear=[...E.catalog([S.world]).items.filter(x=>x.category==='arme').slice(0,3),...E.catalog([S.world]).items.filter(x=>x.category==='consommable').slice(0,2),...E.catalog([S.world]).items.filter(x=>x.category==='armure').slice(0,1)];return `${brand()}${heading('Collection des designs','Exemples cliquables — 7 raretés, 3 finitions, équipements.',true)}<div class=\"actions dual-cta\">${button('Retour collection','page','data-page=\"collection\"','primary play-xl play-alt')}</div><div class=\"design-gallery\"><h2>Personnages</h2><div class=\"atelier-grid\">${samples.flatMap(h=>['black','white','gold'].map(f=>`<button class=\"design-tile panel\" data-action=\"inspect\" data-id=\"${esc(h.id)}\" data-finish=\"${f}\"><span class=\"eyebrow\">${E.LABELS[h.rarity7||h.rarity]} · ${f==='white'?'Blanche':f==='gold'?'Dorée':'Noire'}</span>${card(h,{finish:f,inspect:false})}</button>`)).join('')}</div><h2>Équipements & bonus</h2><div class=\"atelier-grid gear-gallery\">${gear.flatMap(g=>['black','white','gold'].map(f=>`<button class=\"design-tile panel\" data-action=\"inspect\" data-id=\"${esc(g.id)}\" data-finish=\"${f}\"><span class=\"eyebrow\">${esc(g.category||'objet')} · ${f==='gold'?'Dorée':f==='white'?'Blanche':'Noire'}</span>${card(g,{finish:f,inspect:false})}</button>`)).join('')}</div></div>`}"""

ai = app.find("function atelier(")
aj = app.find("\nfunction ", ai + 1)
if ai >= 0:
    app = app[:ai] + NEW_ATELIER + "\n" + app[aj:]
    changes.append("atelier true design gallery")
    print("OK atelier gallery")

# Add gallery entry in collection tools
if "data-page=\"atelier\"" not in app[app.find("function collection(") : app.find("function collection(") + 2500]:
    # insert after collection heading - find filter-reset or collection-tools
    arepl(
        "button('Réinitialiser','filter-reset','','quiet')",
        "button('Réinitialiser','filter-reset','','quiet')}${button('Designs','page','data-page=\"atelier\"','outline')}",
        "collection designs button",
    )

# heading back=true uses small Retour back - for atelier we need back to collection
# check heading function - back uses data-action back -> modes. Fix atelier to use explicit button (done).

# ========== 9) Packs page: no greyed; use diverse arts; preview fix ==========
# Remove disabled grey look via CSS; ensure pack images not broken
# Fix pack spot to use pack-open on hover via CSS

# ========== 10) Card face object-position + equipment contain ==========
# Fix in cards.js img styles for portraits centered
cj = cards_p.read_text(encoding="utf-8")
if 'object-position:50% 18%' not in cj and "v21-card-art" in cj:
    # CSS will handle
    pass
# Ensure equipment photo uses object-fit contain via class already v21-equip-photo

# Force rarity class to use rarity7 for coloring (use visibleTier as primary rarity class)
cj2 = cj.replace(
    "' rarity-'+E(rarity)+' rarity7-'+E(visibleTier)",
    "' rarity-'+E(visibleTier)+' rarity7-'+E(visibleTier)",
)
if cj2 != cj:
    cards_p.write_text(cj2, encoding="utf-8")
    changes.append("cards rarity class = rarity7")
    print("OK rarity class")

app_p.write_text(app, encoding="utf-8")
eng_p.write_text(eng, encoding="utf-8")

# ========== CSS coherence ==========
EXTRA = r"""

/* Dual CTA: same shape as Jouer, alternate color only */
.actions.dual-cta{
  display:flex!important;
  flex-wrap:wrap;
  gap:14px;
  align-items:center;
}
.button.primary.play-xl.play-alt,
button.primary.play-xl.play-alt{
  background:linear-gradient(110deg,#1e3a5fee,#3d6dbbdd 50%,#1a3355ed)!important;
  border-color:#a8c4ff!important;
  box-shadow:inset 0 0 14px #7eb0ff4a,0 0 12px #4a7fff45!important;
  color:#eef5ff!important;
  text-shadow:0 2px 3px #0a1830!important;
}
.button.primary.play-xl.play-alt:hover:not(:disabled){
  filter:brightness(1.12);
}

/* Worlds/setup: CTA in front, no scroll hunt */
.sticky-cta{
  position:sticky;
  top:12px;
  z-index:5;
}
.world-detail.sticky-cta .actions.dual-cta{
  margin:12px 0 16px!important;
  order:-1;
}
.world-detail .world-landscape{
  max-height:200px;
  width:100%;
  object-fit:cover;
  border-radius:10px;
  margin:12px 0;
}
.setup-panel.sticky-cta .actions.dual-cta{
  margin-top:18px;
}

/* Mystery V28 validated */
.a-mystery.v28-mystery{
  aspect-ratio:2/3;
  display:flex;
  flex-direction:column;
  align-items:center;
  justify-content:center;
  gap:10px;
  padding:18px 14px;
  text-align:center;
  border:4px solid #c3a56a!important;
  border-radius:15px;
  background:radial-gradient(ellipse at 50% 35%,#3a3b61,#0a1128 65%)!important;
  color:#e6cc98;
  box-shadow:0 0 0 2px #08122c, inset 0 0 0 2px #c8ab7077, 0 12px 24px #0008!important;
}
.a-mystery .v14-mystery-orbit{
  width:58%;
  aspect-ratio:1;
  border:1px solid #eccb8855;
  border-radius:50%;
  display:grid;
  place-items:center;
  box-shadow:0 0 0 12px #cdb56a0a,0 0 0 25px #cdb56a08;
  font-size:clamp(28px,12cqw,52px);
  font-weight:800;
  color:#ffe4a3;
}
.a-mystery .mystery-title,
.a-mystery h2{
  margin:0;
  font-size:clamp(12px,5cqw,18px);
  color:#e6cc98;
  font-style:italic;
}
.a-mystery .mystery-text{margin:0;font-size:clamp(10px,3.6cqw,13px);opacity:.85;max-width:18ch}
.a-mystery small{letter-spacing:.14em;font-size:clamp(8px,3cqw,11px);opacity:.75}

/* Draft recruited / reveal: center art */
.pick-reveal .v21-face .v21-card-art img,
.draft-offers .v21-face .v21-card-art img,
.v21-face .v21-card-art img{
  object-fit:cover!important;
  object-position:50% 18%!important;
}
.v21-face.v21-equipment .v21-card-art img.v21-equip-photo{
  object-fit:contain!important;
  object-position:50% 50%!important;
  padding:8%!important;
}
.v21-face .v21-card-art.missing{
  background:linear-gradient(160deg,#24344a,#121a28)!important;
}

/* Packs: no grey disabled look on available; preview stable */
.pack-choice{opacity:1!important;filter:none!important}
.pack-choice:disabled,
.pack-choice[disabled]{opacity:1!important}
.pack-choice img{
  width:100%;
  max-width:160px;
  aspect-ratio:2/3;
  object-fit:contain!important;
  object-position:center!important;
  background:transparent;
}
.pack-spot .big-pack{
  width:min(220px,70%);
  height:auto;
  aspect-ratio:2/3;
  object-fit:contain!important;
  rotate:0deg!important;
}
.button.outline:not(:disabled){opacity:1}
.pack-shelf .button[disabled]{
  opacity:.45;
}

/* Design gallery */
.design-gallery{margin-top:18px}
.design-gallery h2{margin:22px 0 14px}
.design-tile{
  display:flex;
  flex-direction:column;
  gap:8px;
  padding:12px!important;
  border:1px solid var(--line);
  background:linear-gradient(145deg,#12213eea,#080f25f2);
  cursor:pointer;
  text-align:left;
}
.design-tile:hover{border-color:var(--gold2);box-shadow:0 0 16px #e8bc6f44}
.design-tile .eyebrow{font-size:10px}
.atelier-grid{
  display:grid;
  grid-template-columns:repeat(auto-fill,minmax(160px,1fr));
  gap:16px;
}
"""

if "Dual CTA: same shape as Jouer" not in css:
    css_p.write_text(css + EXTRA, encoding="utf-8")
    print("OK css extras")
else:
    print("css already")

print("TOTAL", len(changes), changes)
