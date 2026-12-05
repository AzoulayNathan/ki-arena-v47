# -*- coding: utf-8 -*-
"""Shop reroll 25ẑ doubling + combat cin47 sizing + cache bump."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def patch_engine():
    p = ROOT / "src/v40/engine.js"
    t = p.read_text(encoding="utf-8")
    old_enter = "else if(n.kind==='shop'){r.phase='shop';r.stock=makeStock(r)}"
    new_enter = "else if(n.kind==='shop'){r.phase='shop';r.shopMode=null;r.shopRerollCost=25;r.stock=makeStock(r)}"
    if old_enter not in t:
        raise SystemExit("enterNode shop branch not found")
    t = t.replace(old_enter, new_enter, 1)

    marker = "export function buy(r,token)"
    if "export function rerollShop" not in t:
        reroll = (
            "export function shopRerollPrice(r){return Math.max(25,r.shopRerollCost|0||25);}\n"
            "export function rerollShop(r){if(r.phase!=='shop'||r.shopMode==='sell')return false;"
            "const cost=shopRerollPrice(r);if(r.coins<cost)return false;"
            "r.coins-=cost;r.shopRerollCost=cost*2;r.stock=makeStock(r);r.revision++;return true;}\n"
        )
        t = t.replace(marker, reroll + marker, 1)
    p.write_text(t, encoding="utf-8")
    print("engine: rerollShop ok")

def patch_app():
    p = ROOT / "src/v40/app.js"
    t = p.read_text(encoding="utf-8")

    old_actions = '<div class="actions center">${button(\'Continuer la route\',\'leave\',\'\',\'primary\')}</div>`'
    # shop() ends with actions - replace to include reroll when not sell-only
    old_shop_tail = (
        " <div class=\"actions center\">${button('Continuer la route','leave','','primary')}</div>`"
    )
    new_shop_tail = (
        " ${sellOnly?'':(()=>{const cost=E.shopRerollPrice(r);"
        "return `<div class=\"panel shop-reroll-box\"><h3>Relancer l’étalage</h3>"
        "<p class=\"subtle\">Nouveau stock · 1 allié, armes/armures, relique, mystère. Le prix double après chaque relance.</p>"
        "${button(icon('refresh')+' Relancer · '+cost+'ẑ','shop-reroll',"
        "`${r.coins<cost?'disabled':''}`,'outline')}</div>`;})()}"
        "<div class=\"actions center\">${button('Continuer la route','leave','','primary')}</div>`"
    )
    if old_shop_tail not in t:
        raise SystemExit("shop actions tail not found")
    t = t.replace(old_shop_tail, new_shop_tail, 1)

    old_buy = "if(a==='buy'){const o=R().stock.find(x=>x.token===el.dataset.token);if(perform(()=>E.buy(R(),o.token)))showReveal(ALL.byId.get(o.id),o.finish,'ACHAT EFFECTUÉ');return}"
    new_buy = (
        "if(a==='shop-reroll'){const cost=E.shopRerollPrice(R());"
        "if(perform(()=>E.rerollShop(R()))){toast('Étalage renouvelé · −'+cost+'ẑ');cue('click')} "
        "else toast('Pas assez de zénis pour relancer.');return}"
        + old_buy
    )
    if "shop-reroll" not in t:
        if old_buy not in t:
            raise SystemExit("buy handler not found")
        t = t.replace(old_buy, new_buy, 1)

    # leave clears reroll cost too
    old_leave = "if(a==='leave'){perform(()=>{const r=R();r.shopMode=null;return E.nextNode(r)});return}"
    new_leave = "if(a==='leave'){perform(()=>{const r=R();r.shopMode=null;r.shopRerollCost=25;return E.nextNode(r)});return}"
    if old_leave in t:
        t = t.replace(old_leave, new_leave, 1)

    p.write_text(t, encoding="utf-8")
    print("app: shop-reroll ok")

def patch_css():
    p = ROOT / "src/v44/cards.css"
    t = p.read_text(encoding="utf-8")
    block = """
/* Combat / précombat : faces cinéma (cin47) — plus de .v21-face */
.fighter .v44-card-shell,
.battle-team .v44-card-shell,
.pre-team .v44-card-shell,
.shop-offer .v44-card-shell,
.reward-option .v44-card-shell{
  width:100%!important;
  max-width:100%!important;
  display:block;
  min-width:0;
}
.fighter .cin47,
.battle-team .cin47,
.pre-team .cin47,
.shop-offer .cin47,
.reward-option .cin47{
  width:100%!important;
  max-width:100%!important;
  aspect-ratio:2/3;
  height:auto!important;
  min-height:0;
  display:block;
  container-type:inline-size;
}
.fighter .v44-card-shell.compact{max-width:100%!important}
.fighter .cin47.small-face .cin47-effects{display:none}
.fighter .cin47.small-face .cin47-name small{display:none}
.shop-reroll-box{margin:18px 0;padding:16px 18px}
.shop-reroll-box h3{margin:0 0 6px;font-size:16px}
.shop-reroll-box .subtle{margin:0 0 12px}
"""
    if "Combat / précombat : faces cinéma" not in t:
        t = t.rstrip() + "\n" + block
        p.write_text(t, encoding="utf-8")
        print("cards.css: combat cin47 sizing ok")
    else:
        print("cards.css: already patched")

def patch_index():
    p = ROOT / "index.html"
    t = p.read_text(encoding="utf-8")
    t2 = t.replace("?v=shop1", "?v=shop2")
    if t2 == t:
        t2 = t.replace("?v=shop2", "?v=shop3") if "?v=shop2" in t else t
        if "?v=" in t and t2 == t:
            # force bump any v=
            import re
            t2 = re.sub(r"\?v=[^\"']+", "?v=shop2", t)
    p.write_text(t2, encoding="utf-8")
    print("index cache bump ok")

def patch_catalog_gear_portraits():
    """Wire OBJECT_ART / recovered / approved paths onto gear + relics in catalog()."""
    p = ROOT / "src/v40/engine.js"
    t = p.read_text(encoding="utf-8")
    if "OBJECT_ART" not in t.split("export function catalog", 1)[0]:
        # ensure import
        if "from '../v43/object-art.js'" not in t:
            needle = "import {PORTRAITS40} from './portraits.js';"
            if needle not in t:
                raise SystemExit("PORTRAITS40 import missing")
            t = t.replace(
                needle,
                needle + "\nimport {OBJECT_ART} from '../v43/object-art.js';",
                1,
            )
    old_items = (
        "const items=c.items.map(g=>withGearStats({...g,legacyRarity:g.rarity,rarity:g.rarity7,effects:g.effects.map(e=>({...e}))}));"
        "const relics=RELICS25.filter(x=>ws.includes(x.universe));"
    )
    new_items = (
        "const gearPortrait=g=>{const rec=APPROVED_ART[g.id]||RECOVERED_ART[g.id]||OBJECT_ART[g.id];"
        "return rec?{portrait:rec.path,artStatus:rec.status||'ORIGINAL_DESIGNED'}:{portrait:g.portrait||null,artStatus:g.artStatus||'MISSING'};};"
        "const items=c.items.map(g=>{const art=gearPortrait(g);return withGearStats({...g,legacyRarity:g.rarity,rarity:g.rarity7,portrait:art.portrait,artStatus:art.artStatus,effects:g.effects.map(e=>({...e}))});});"
        "const relics=RELICS25.filter(x=>ws.includes(x.universe)).map(x=>{const art=gearPortrait(x);return {...x,portrait:art.portrait,artStatus:art.artStatus};});"
    )
    if "const gearPortrait=g=>" not in t:
        if old_items not in t:
            raise SystemExit("catalog items line not found")
        t = t.replace(old_items, new_items, 1)
    # atelier: prefer gear with real art path
    app = ROOT / "src/v40/app.js"
    at = app.read_text(encoding="utf-8")
    old_gs = (
        "const gearCats=[['arme','Armes'],['armure','Armures'],['outil','Outils'],['consommable','Consommables']];\n"
        " const gearSamples=gearCats.map(([k,label])=>{const g=cat.items.find(x=>x.category===k&&x.portrait)||cat.items.find(x=>x.category===k);return g?{g,label}:null}).filter(Boolean);"
    )
    new_gs = (
        "const gearCats=[['arme','Armes'],['armure','Armures'],['outil','Outils'],['consommable','Bonus / consommables']];\n"
        " const pickGear=(k)=>{const pool=cat.items.filter(x=>x.category===k);const scored=pool.filter(x=>x.portrait&&!String(x.portrait).includes('missing'));"
        "return scored.find(x=>['LOCAL_SUBJECT_REVIEWED','SOURCE_APPROVED','SOURCE_CANDIDATE_LOCAL'].includes(x.artStatus))||scored[Math.floor(scored.length*.3)]||scored[0]||pool[0];};\n"
        " const gearSamples=[...gearCats.map(([k,label])=>{const g=pickGear(k);return g?{g,label}:null}),"
        "(cat.relics[0]?{g:cat.relics.find(r=>r.portrait)||cat.relics[0],label:'Reliques'}:null)].filter(Boolean);"
    )
    if old_gs in at:
        at = at.replace(old_gs, new_gs, 1)
        app.write_text(at, encoding="utf-8")
        print("atelier: pick gear with portrait ok")
    else:
        print("atelier: gearCats block already changed or missing")
    p.write_text(t, encoding="utf-8")
    print("catalog: gear portraits wired")

if __name__ == "__main__":
    patch_engine()
    patch_app()
    patch_css()
    patch_index()
    patch_catalog_gear_portraits()
    print("DONE")
