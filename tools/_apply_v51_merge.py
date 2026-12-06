# -*- coding: utf-8 -*-
"""Merge KI_ARENA_V51_PATCH_CARTES_PACKS into live game without losing V50/shop work."""
from __future__ import annotations
import re
import shutil
from pathlib import Path

GAME = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
PATCH = Path(r"C:\Users\User\Downloads\KI_ARENA_V51_PATCH_CARTES_PACKS_EXTRACT")
BACKUP = GAME / "_backup_pre_v51"


def backup(rel: str):
    src = GAME / rel
    if not src.exists():
        return
    dst = BACKUP / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def copy_tree(rel: str):
    src, dst = PATCH / rel, GAME / rel
    if src.is_file():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print("file", rel)
        return
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    print("tree", rel, "files", sum(1 for _ in dst.rglob("*") if _.is_file()))


def replace_file(rel: str):
    backup(rel)
    shutil.copy2(PATCH / rel, GAME / rel)
    print("replaced", rel)


def patch_engine():
    backup("src/v40/engine.js")
    p = GAME / "src/v40/engine.js"
    t = p.read_text(encoding="utf-8")
    if "from '../v51/editions.js'" not in t:
        t = "import {finishMultiplier,gearMultiplier} from '../v51/editions.js';\n" + t
    # unit()
    t = re.sub(
        r"export function unit\(h,finish='black'\)\{const mul=finish==='gold'\?1\.1:1;",
        "export function unit(h,finish='black'){const mul=finishMultiplier(finish);",
        t,
        count=1,
    )
    # gear boost multipliers in equippedCard
    old_mul = "const mul=g.finish==='gold'?1.12:g.finish==='white'?1.04:1;"
    new_mul = "const mul=gearMultiplier(g.finish);"
    if old_mul in t:
        t = t.replace(old_mul, new_mul, 1)
    elif "gearMultiplier(g.finish)" not in t:
        # broader pattern
        t2 = re.sub(
            r"const mul=g\.finish==='gold'\?[^;]+;",
            new_mul,
            t,
            count=1,
        )
        if t2 == t:
            raise SystemExit("equippedCard gear mul not found")
        t = t2
    # also sell/shop prices that only know gold/white — leave as-is (ultimate/infinite can reuse gold-ish later)
    # shop stock finishes can stay black/white/gold for run offers; editions are mainly pack-side
    p.write_text(t, encoding="utf-8")
    print("engine patched")


def patch_app():
    backup("src/v40/app.js")
    p = GAME / "src/v40/app.js"
    t = p.read_text(encoding="utf-8")
    patch_app_src = (PATCH / "src/v40/app.js").read_text(encoding="utf-8")

    # imports
    if "from '../v51/editions.js'" not in t:
        t = t.replace(
            "import {mapMarkup48} from '../v48/map.js';",
            "import {FINISHES,EDITION_LABEL,normalizeFinish,finishMultiplier} from '../v51/editions.js';\n"
            "import {launchPack,packArt,packColor} from '../v51/packs.js';\n"
            "import {mapMarkup48} from '../v48/map.js';",
            1,
        )
    elif "launchPack" not in t.split("from '../v51/packs.js'", 1)[0] if "v51/packs" in t else True:
        if "from '../v51/packs.js'" not in t:
            t = t.replace(
                "import {FINISHES,EDITION_LABEL,normalizeFinish,finishMultiplier} from '../v51/editions.js';\n",
                "import {FINISHES,EDITION_LABEL,normalizeFinish,finishMultiplier} from '../v51/editions.js';\n"
                "import {launchPack,packArt,packColor} from '../v51/packs.js';\n",
                1,
            )

    # card() mystery + normalizeFinish
    old_card = (
        "function card(h,{finish='black',unit=null,compact=false,inspect=true,hidden=false,cls=''}={})"
        "{if(!h)return '';if(hidden)return `<div class=\"v44-card-shell a-mystery v14-mystery ${cls}\" data-face=\"v14-mystery\" "
        "role=\"img\" aria-label=\"Proposition mystère\"><div class=\"v14-mystery-orbit\"><span>?</span></div>"
        "<small>UN DESTIN INCONNU</small><h2>Le choix du mystère</h2><p>Il attend ta décision pour se révéler.</p>"
        "<strong>Choisir le mystère →</strong></div>`;"
        "const skin=['black','white','gold'].includes(finish)?finish:'black';"
    )
    new_card_start = (
        "function card(h,{finish='black',unit=null,compact=false,inspect=true,hidden=false,cls=''}={})"
        "{if(!h)return '';if(hidden)return `<div class=\"v44-card-shell a-mystery v14-mystery ${cls}\" data-face=\"v14-mystery\" "
        "role=\"img\" aria-label=\"Proposition mystère\"><div class=\"mystery51-back\"><i></i><span>?</span><b>Mystère</b></div></div>`;"
        "const skin=normalizeFinish(finish);"
    )
    if old_card in t:
        t = t.replace(old_card, new_card_start, 1)
    elif "mystery51-back" not in t:
        # try shorter mystery block replace
        t = t.replace(
            "<div class=\"v14-mystery-orbit\"><span>?</span></div><small>UN DESTIN INCONNU</small><h2>Le choix du mystère</h2><p>Il attend ta décision pour se révéler.</p><strong>Choisir le mystère →</strong></div>`;const skin=['black','white','gold'].includes(finish)?finish:'black';",
            "<div class=\"mystery51-back\"><i></i><span>?</span><b>Mystère</b></div></div>`;const skin=normalizeFinish(finish);",
            1,
        )
        if "mystery51-back" not in t:
            raise SystemExit("card mystery/finish patch failed")

    # footer version
    t = t.replace("KI ARENA · V47", "KI ARENA · V51")
    t = t.replace("KI ARENA · V50", "KI ARENA · V51")

    # home pack image -> v51 pack art
    t = re.sub(
        r'<img src="assets/worlds/\$\{worldSlug\(S\.world\)\}/pack-closed\.webp[^"]*" alt="Pack \$\{E\.NAMES\[S\.world\]\}">',
        '<img src="${packArt(worldSlug(S.world))}" alt="Pack ${E.NAMES[S.world]}">',
        t,
        count=1,
    )

    # collection finish select: 5 editions
    old_fin_sel = (
        "<label>Finition affichée<select id=\"filter-finish\">"
        "${[['black','Noire'],['white','Blanche'],['gold','Dorée spéciale']].map(([v,n])=>"
        "`<option value=\"${v}\" ${filter.finish===v?'selected':''}>${n}</option>`).join('')}</select></label>"
    )
    new_fin_sel = (
        "<label>Finition affichée<select id=\"filter-finish\">"
        "${FINISHES.map(f=>[f,EDITION_LABEL[f]]).map(([v,n])=>"
        "`<option value=\"${v}\" ${filter.finish===v?'selected':''}>${n}</option>`).join('')}</select></label>"
    )
    if old_fin_sel in t:
        t = t.replace(old_fin_sel, new_fin_sel, 1)
    elif "FINISHES.map(f=>[f,EDITION_LABEL[f]])" not in t:
        t = re.sub(
            r"<label>Finition affichée<select id=\"filter-finish\">[\s\S]*?</select></label>",
            new_fin_sel,
            t,
            count=1,
        )

    # details() should use finishMultiplier for displayed stats when possible — soft: keep existing if already unit-aware

    # Replace packs() function with V51 shop51 version from patch
    m_pack = re.search(r"function packs\(\)\{[\s\S]*?\nfunction ", t)
    m_pack_src = re.search(r"function packs\(\)\{[\s\S]*?\nfunction ", patch_app_src)
    if not m_pack or not m_pack_src:
        raise SystemExit("packs() not found")
    # keep trailing "function " of next fn
    new_packs = m_pack_src.group(0)
    t = t[: m_pack.start()] + new_packs + t[m_pack.end() :]

    # atelier finishes: include ultimate/infinite
    # Expand finishes arrays used in atelier
    t = t.replace(
        "const finishes=['black','white','gold'];",
        "const finishes=FINISHES;",
        1,
    )
    # eyebrow labels for finishes in atelier tiles
    t = t.replace(
        "${f==='white'?'Blanche':f==='gold'?'Dorée':'Noire'}",
        "${EDITION_LABEL[f]||f}",
    )
    t = t.replace(
        "${esc(label)} · ${f==='gold'?'Dorée':f==='white'?'Blanche':'Noire'}",
        "${esc(label)} · ${EDITION_LABEL[f]||f}",
    )

    # Replace open-packs handler with launchPack theatre
    m_open = re.search(r"if\(a==='open-packs'\)\{[\s\S]*?return\}", t)
    m_open_src = re.search(r"if\(a==='open-packs'\)\{[\s\S]*?return\}", patch_app_src)
    if not m_open or not m_open_src:
        raise SystemExit("open-packs handler not found")
    t = t[: m_open.start()] + m_open_src.group(0) + t[m_open.end() :]

    # Escape key for pack51 stage (patch uses data-skip)
    if "pack51-stage" not in t[t.find("document.addEventListener('keydown'") :]:
        t = t.replace(
            "const packStage=document.querySelector('.pack47-stage');if(packStage){(packStage.querySelector('[data-pack-close]')||packStage.querySelector('button'))?.click();return}",
            "const packStage=document.querySelector('.pack51-stage,.pack47-stage');if(packStage){(packStage.querySelector('[data-skip],[data-pack-close]')||packStage.querySelector('button'))?.click();return}",
            1,
        )

    # details finishMultiplier for attack display when no unit — optional soft patch
    if "finishMultiplier(finish)" not in t and "function details(" in t:
        t = t.replace(
            "Puissance ${(unit?.attack??h.attack)}",
            "Puissance ${(unit?.attack??Math.round((h.attack||0)*finishMultiplier(finish)))}",
        )

    p.write_text(t, encoding="utf-8")
    print("app patched")


def patch_index():
    backup("index.html")
    p = GAME / "index.html"
    t = p.read_text(encoding="utf-8")
    # bump title + add polish + cache
    t = re.sub(r"<title>[^<]*</title>", "<title>KI ARENA V51 · Les légendes s’éveillent</title>", t, count=1)
    if "src/v51/polish.css" not in t:
        t = t.replace(
            '<link rel="stylesheet" href="src/v50/combat.css?v=shop2">',
            '<link rel="stylesheet" href="src/v50/combat.css?v=v51">'
            '\n<link rel="stylesheet" href="src/v51/polish.css?v=v51">',
            1,
        )
        if "src/v51/polish.css" not in t:
            t = t.replace(
                'href="src/v50/combat.css',
                'href="src/v50/combat.css',
            )
            # insert before </head>
            t = t.replace(
                "</head>",
                '<link rel="stylesheet" href="src/v51/polish.css?v=v51"></head>',
                1,
            )
    # bump all cache tokens
    t = re.sub(r"\?v=[^\"']+", "?v=v51", t)
    if 'src="src/v40/app.js' in t and "?v=" not in t.split('src="src/v40/app.js', 1)[1][:20]:
        t = t.replace('src="src/v40/app.js"', 'src="src/v40/app.js?v=v51"')
    p.write_text(t, encoding="utf-8")
    print("index patched")


def patch_sell_prices():
    """Give ultimate/infinite a bit more sell value in shop UI (app-side)."""
    p = GAME / "src/v40/app.js"
    t = p.read_text(encoding="utf-8")
    # unit sell
    t = t.replace(
        "(u.finish==='gold'?12:u.finish==='white'?4:0)",
        "(u.finish==='infinite'?20:u.finish==='ultimate'?16:u.finish==='gold'?12:u.finish==='white'?4:0)",
    )
    t = t.replace(
        "(it.finish==='gold'?10:0)",
        "(it.finish==='infinite'?16:it.finish==='ultimate'?13:it.finish==='gold'?10:0)",
    )
    p.write_text(t, encoding="utf-8")
    print("sell premiums for ultimate/infinite")


def main():
    BACKUP.mkdir(exist_ok=True)
    # assets + modules
    copy_tree("assets/v51")
    copy_tree("src/v51")
    replace_file("src/v47/cards.js")
    replace_file("src/v21/finish.js")
    replace_file("src/v19/collection-rewards.js")
    # docs/tests/preview
    for rel in ["tests/v51.test.mjs", "LIRE_V51.md", "APERCU_V51_CARTES_PACKS.html", "TESTER_V51.bat"]:
        if (PATCH / rel).exists():
            copy_tree(rel) if (PATCH / rel).is_dir() else replace_file(rel) if (GAME / rel).exists() or True else None
            src, dst = PATCH / rel, GAME / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            print("copied", rel)
    patch_engine()
    patch_app()
    patch_sell_prices()
    patch_index()
    print("V51 MERGE DONE")


if __name__ == "__main__":
    main()
