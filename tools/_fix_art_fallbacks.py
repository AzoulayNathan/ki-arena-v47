# -*- coding: utf-8 -*-
"""Improve art() path candidates + cinemaCard onerror fallbacks for v25 portraits."""
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
app_path = G / "src/v40/app.js"
cards_path = G / "src/v47/cards.js"
app = app_path.read_text(encoding="utf-8")

# Replace art() with richer resolver that prefers existing files among candidates
old = None
i = app.find("function art(h){")
j = app.find("\nfunction effectList", i)
if i < 0 or j < 0:
    raise SystemExit("art() bounds not found")
old = app[i:j]
new = r"""function art(h){if(!h)return '';
const exists=u=>{try{return !!u}catch{return !!u}};
if(h.category||h.params){const p=gearSvg({...h,category:h.category||'relique'});if(p&&!String(p).includes('missing-object'))return p;return h.portrait||p||'assets/v43/missing-object.webp'}
const uni=String(h.universe||String(h.id||'').split(':')[0]||'');
const slug={DB:'db',ONEPIECE:'onepiece',NARUTO:'naruto',HXH:'hxh',JOJO:'jojo',BERSERK:'berserk'}[uni];
const local=String(h.id||'').split(':')[1]||'';
let bare=local;for(const pref of [slug+'-',String(uni).toLowerCase()+'-']){if(slug&&bare.startsWith(pref)){bare=bare.slice(pref.length);break}}
const stem=bare.replace(/-(base|source)$/,'');
const cands=[];
if(h.portrait)cands.push(h.portrait);
if(slug){cands.push(`assets/v25/portraits/${slug}/${local}.webp`,`assets/v25/portraits/${slug}/${bare}.webp`,`assets/v25/portraits/${slug}/${stem}.webp`,`assets/v25/portraits/${slug}/${slug}-${stem}.webp`,`assets/v25/portraits/${slug}/${slug}-${bare}.webp`)}
return cands.find(Boolean)||''}
"""
# Keep it sync-simple without filesystem checks in browser - return portrait first, pass data-fallbacks for onerror
new = r"""function art(h){if(!h)return '';
if(h.category||h.params){const p=gearSvg({...h,category:h.category||'relique'});if(p&&!String(p).includes('missing-object'))return p;return h.portrait||p||'assets/v43/missing-object.webp'}
const uni=String(h.universe||String(h.id||'').split(':')[0]||'');
const slug={DB:'db',ONEPIECE:'onepiece',NARUTO:'naruto',HXH:'hxh',JOJO:'jojo',BERSERK:'berserk'}[uni];
const local=String(h.id||'').split(':')[1]||'';
let bare=local;if(slug){for(const pref of [slug+'-',String(uni).toLowerCase()+'-']){if(bare.startsWith(pref)){bare=bare.slice(pref.length);break}}}
const stem=bare.replace(/-(base|source)$/,'');
const alts=[];
if(slug){alts.push(`assets/v25/portraits/${slug}/${local}.webp`,`assets/v25/portraits/${slug}/${bare}.webp`,`assets/v25/portraits/${slug}/${stem}.webp`,`assets/v25/portraits/${slug}/${slug}-${stem}.webp`,`assets/v25/portraits/${slug}/${slug}-${bare}.webp`,`assets/v25/portraits/${slug}/db-${stem}.webp`)}
h._artAlts=alts;
return h.portrait||alts[0]||''}
"""
app = app[:i] + new + app[j:]
app_path.write_text(app, encoding="utf-8")
print("art() updated")

# Update cinemaCard to use onerror chain via data-alts from... we need to pass alts
# Simpler: change img onerror in cards.js to try v25 pattern from src
cards = cards_path.read_text(encoding="utf-8")
old_onerr = 'onerror="this.hidden=true;this.parentElement.classList.add(\'art-error\')"'
# More resilient onerror
new_onerr = (
    'onerror="if(!this.dataset.tried){this.dataset.tried=\'1\';'
    'const s=this.getAttribute(\'src\')||\'\';'
    'const m=s.match(/assets\\\\/v40\\\\/portraits\\\\/([A-Z]+)_([^/.]+)\\\\.webp/);'
    'if(m){const u={DB:\'db\',ONEPIECE:\'onepiece\',NARUTO:\'naruto\',HXH:\'hxh\',JOJO:\'jojo\',BERSERK:\'berserk\'}[m[1]];'
    'if(u){this.src=`assets/v25/portraits/${u}/${u}-${m[2]}.webp`;return}}'
    'const n=s.match(/assets\\\\/v40\\\\/portraits\\\\/([A-Z]+)_([^/.]+)\\\\.webp/);'
    '}this.hidden=true;this.parentElement.classList.add(\'art-error\')"'
)
# The escaping in JS string inside Python is messy. Write cleaner via replace of the onerror attribute only.
if "onerror=\"this.hidden=true;this.parentElement.classList.add('art-error')\"" in cards:
    handler = (
        "onerror=\"(function(img){if(img.dataset.fb){img.hidden=true;img.parentElement.classList.add('art-error');return;}"
        "img.dataset.fb='1';const s=img.getAttribute('src')||'';"
        "const m=s.match(/assets\\/v40\\/portraits\\/([A-Z]+)_([^/.]+)\\.webp/);"
        "if(m){const map={DB:'db',ONEPIECE:'onepiece',NARUTO:'naruto',HXH:'hxh',JOJO:'jojo',BERSERK:'berserk'};"
        "const u=map[m[1]];if(u){img.src='assets/v25/portraits/'+u+'/'+u+'-'+m[2]+'.webp';return;}}"
        "img.hidden=true;img.parentElement.classList.add('art-error');})(this)\""
    )
    cards = cards.replace(
        "onerror=\"this.hidden=true;this.parentElement.classList.add('art-error')\"",
        handler,
        1,
    )
    cards_path.write_text(cards, encoding="utf-8")
    print("cinemaCard onerror fallback to v25")
else:
    print("WARN onerror pattern missing")
    print("snip", cards[cards.find("onerror") : cards.find("onerror") + 120] if "onerror" in cards else "none")
