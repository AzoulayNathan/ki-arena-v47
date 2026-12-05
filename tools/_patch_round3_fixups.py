# -*- coding: utf-8 -*-
from pathlib import Path
import re, shutil, subprocess, hashlib

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
app_p = V44 / "src/v40/app.js"
app = app_p.read_text(encoding="utf-8")

fixes = []

# pack-reveal reschedule
m = re.search(r"if\(a==='pack-reveal'\)\{[^}]+return\}", app)
if m:
    body = m.group(0)
    (OUT / "_r3_pr_now.js").write_text(body, encoding="utf-8")
    if "schedulePackAutoReveal" not in body:
        new_pr = """if(a==='pack-reveal'){const i=Number(el.dataset.index);if(revealed.has(i)){const o=packCards[i];showInspect(o.id,o.finish)}else{revealed.add(i);cue('reward');el.classList.add('revealed');el.setAttribute('aria-label','Examiner la carte '+(i+1));schedulePackAutoReveal()}return}"""
        app = app[: m.start()] + new_pr + app[m.end() :]
        fixes.append("pack-reveal reschedule")
    else:
        fixes.append("pack-reveal already ok")

# reveal-all should cancel auto or finish
m = re.search(r"if\(a==='reveal-all'\)\{[^}]+return\}", app)
if m and "clearTimeout(packAutoTimer)" not in m.group(0):
    # extend carefully - may be multi-line
    pass
m = re.search(r"if\(a==='reveal-all'\)\{.*?return\}", app, re.S)
if m:
    (OUT / "_r3_ra_now.js").write_text(m.group(0)[:500], encoding="utf-8")
    if "clearTimeout(packAutoTimer)" not in m.group(0):
        new_ra = m.group(0).replace(
            "cue('reward')",
            "clearTimeout(packAutoTimer);cue('reward')",
            1,
        )
        app = app[: m.start()] + new_ra + app[m.end() :]
        fixes.append("reveal-all clears auto")

# Verify settings checkbox exists
print("settings-pack-auto", "settings-pack-auto" in app)
print("pack-auto-reveal", "pack-auto-reveal" in app)
print("schedulePackAutoReveal", "function schedulePackAutoReveal" in app)
print("eventArt", "function eventArt" in app)
print("v14-mystery", "v14-mystery" in app)
print("impact-ring", "impact-ring" in app)
print("amount:.25", "amount:.25" in (V44/"src/v40/engine.js").read_text(encoding="utf-8"))
print("SP +10", "SP +10" in (V44/"src/v21/cards.js").read_text(encoding="utf-8"))

# Fix settings checkbox if missing due to escaping
if "settings-pack-auto" not in app:
    # insert after settings-motion label
    needle = "Animations et effets lumineux</label>"
    if needle in app:
        app = app.replace(
            needle,
            needle
            + '<label class="check"><input type="checkbox" id="settings-pack-auto" ${S.settings.packAutoReveal!==false?\'checked\':\'\'}>Révéler les packs automatiquement (1 carte / 2 s)</label>',
            1,
        )
        fixes.append("settings checkbox inserted")

# Fix pack checkbox in packs page if missing
if 'id="pack-auto-reveal"' not in app:
    needle = "${button('Ouvrir 1 pack'"
    i = app.find(needle)
    if i > 0:
        app = (
            app[:i]
            + '<label class="check pack-auto-check"><input type="checkbox" id="pack-auto-reveal" ${S.settings.packAutoReveal!==false?\'checked\':\'\'}>Auto-révélation (2 s)</label>'
            + app[i:]
        )
        fixes.append("packs checkbox inserted")

# Find better pack arts - targeted search
roots = [
    Path(r"C:\Users\User\Downloads\KI_ARENA_V23_LOCAL\KI_ARENA_V23_LOCAL"),
    Path(r"C:\Users\User\Downloads\KI_ARENA_V31\KI_ARENA_V31"),
    Path(r"C:\Users\User\Downloads\KI_ARENA_V28\KI_ARENA_V28"),
    Path(r"C:\Users\User\Downloads\KI_ARENA_V30\KI_ARENA_V30"),
    Path(r"C:\Users\User\Downloads\KI_ARENA_V32"),
    Path(r"C:\Users\User\Downloads\KI_ARENA_V40"),
    Path(r"C:\Users\User\Downloads\KI_ARENA_V43"),
]
restored = []
for w in ["berserk", "db", "hxh", "jojo", "naruto", "onepiece"]:
    for kind in ["pack-closed.webp", "pack-open.webp"]:
        dst = V44 / "assets/worlds" / w / kind
        cur = dst.stat().st_size if dst.exists() else 0
        best = None
        for root in roots:
            if not root.exists():
                continue
            # limited depth search
            for sub in [
                root / "assets" / "worlds" / w / kind,
                root / "KI_ARENA_V23_LOCAL" / "assets" / "worlds" / w / kind if False else None,
            ]:
                if sub and sub.exists():
                    if best is None or sub.stat().st_size > best.stat().st_size:
                        best = sub
            # one rglob with filter
            try:
                for p in root.glob(f"**/assets/worlds/{w}/{kind}"):
                    if p.exists() and (best is None or p.stat().st_size > best.stat().st_size):
                        best = p
            except Exception:
                pass
        if best and best.exists() and best.stat().st_size > cur:
            if hashlib.md5(best.read_bytes()).digest() != hashlib.md5(dst.read_bytes()).digest():
                shutil.copy2(best, dst)
                restored.append(f"{w}/{kind} {cur}->{best.stat().st_size} from {best}")
        elif best and best.exists() and cur < 60000 and best.stat().st_size >= 40000:
            # replace weak packs even if similar size if different hash and from older validated tree
            if hashlib.md5(best.read_bytes()).hexdigest() != hashlib.md5(dst.read_bytes()).hexdigest():
                # Prefer jojo/berserk already large; for small ones take alternate if visually from known good
                shutil.copy2(best, dst)
                restored.append(f"{w}/{kind} replaced {cur}->{best.stat().st_size}")

(OUT / "_pack_restore.txt").write_text("\n".join(restored) or "none", encoding="utf-8")
print("restored", len(restored))
for r in restored[:20]:
    print(" ", r)

# Ensure navigate('modes') also scrolls
old = "if(S.page==='home')navigate('modes');else{save();render()}"
# already patched with scroll after - check
i = app.find("a==='mode-preview'")
print("mode-preview snip", app[i : i + 280])

# after navigate to modes from home, scroll - enhance navigate or mode-preview
# When navigate('modes') from home, need scroll after render - patch navigate?
if "function navigate" in app:
    # add after render in navigate when page modes/worlds
    m = re.search(r"function navigate\([^)]*\)\{[^}]+\}", app)
    if m:
        (OUT / "_r3_nav.js").write_text(m.group(0), encoding="utf-8")

app_p.write_text(app, encoding="utf-8")
r = subprocess.run(["node", "--check", str(app_p)], capture_output=True, text=True)
print("syntax", r.returncode, (r.stderr or "OK")[:300])
print("fixes", fixes)
