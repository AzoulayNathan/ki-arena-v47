# -*- coding: utf-8 -*-
"""Scrape better pack arts per manga + verify heal text."""
from pathlib import Path
import re, time, urllib.parse, urllib.request, hashlib

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
eng_p = V44 / "src/v40/engine.js"
eng = eng_p.read_text(encoding="utf-8")
# Fix any remaining 35% heal strings in events
eng2 = eng.replace("Rend 35 %", "Rend 25 %").replace("35 % des PV", "25 % des PV")
if eng2 != eng:
    eng_p.write_text(eng2, encoding="utf-8")
    print("event heal text fixed")
else:
    print("event heal text check", "35 %" in eng, "25 %" in eng)

QUERIES = {
    "db": ("Dragon Ball Z card booster pack sealed", "Dragon Ball trading card pack open"),
    "hxh": ("Hunter x Hunter card booster pack", "Hunter x Hunter trading card pack open"),
    "naruto": ("Naruto shippuden card booster pack", "Naruto trading card pack open"),
    "onepiece": ("One Piece card game booster pack", "One Piece card booster pack open"),
    "jojo": ("JoJo Bizarre Adventure card booster pack", "JoJo trading card pack open"),
    "berserk": ("Berserk manga card booster pack", "Berserk trading card pack open"),
}


def bing_img(query):
    url = "https://www.bing.com/images/search?q=" + urllib.parse.quote(query) + "&form=HDRSC2"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    for pat in [
        r"murl&quot;:&quot;(https?://[^&]+?)&quot;",
        r'"murl"\s*:\s*"(https?://[^"]+)"',
    ]:
        m = re.search(pat, html)
        if m:
            return m.group(1).replace("\\u0026", "&")
    return None


def save_webp(url, dest: Path):
    from PIL import Image
    import io

    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = resp.read()
    if len(data) < 3000:
        raise RuntimeError("small")
    im = Image.open(io.BytesIO(data)).convert("RGBA")
    # fit into portrait pack frame
    w, h = im.size
    target_ratio = 2 / 3
    if w / h > target_ratio:
        nw = int(h * target_ratio)
        left = (w - nw) // 2
        im = im.crop((left, 0, left + nw, h))
    else:
        nh = int(w / target_ratio)
        top = max(0, (h - nh) // 2)
        im = im.crop((0, top, w, min(h, top + nh)))
    im = im.resize((400, 600), Image.Resampling.LANCZOS)
    dest.parent.mkdir(parents=True, exist_ok=True)
    im.save(dest, "WEBP", quality=90)
    return dest.stat().st_size

# Only replace smaller packs (db/hxh/naruto/onepiece) to improve
targets = ["db", "hxh", "naruto", "onepiece"]
results = []
for w in targets:
    q_closed, q_open = QUERIES[w]
    for kind, q in [("pack-closed.webp", q_closed), ("pack-open.webp", q_open)]:
        dest = V44 / "assets/worlds" / w / kind
        try:
            img = bing_img(q)
            if not img:
                results.append((w, kind, False, "no url"))
                print("FAIL", w, kind)
                continue
            size = save_webp(img, dest)
            results.append((w, kind, True, size))
            print("OK", w, kind, size)
            time.sleep(0.4)
        except Exception as ex:
            results.append((w, kind, False, str(ex)[:100]))
            print("ERR", w, kind, type(ex).__name__)

print("done", sum(1 for x in results if x[2]), "/", len(results))
