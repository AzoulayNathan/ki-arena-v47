# -*- coding: utf-8 -*-
from pathlib import Path
import re, time, urllib.parse, urllib.request, hashlib
from PIL import Image
import io

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
QUERIES = {
    "db": ["Dragon Ball Z booster pack torn open cards spilling", "Dragon Ball TCG pack ripping open"],
    "naruto": ["Naruto carddass pack open cards", "Naruto shippuden booster pack opened"],
    "onepiece": ["One Piece card game OP booster pack opened", "One Piece TCG pack tear open"],
}


def bing_imgs(query, n=6):
    url = "https://www.bing.com/images/search?q=" + urllib.parse.quote(query) + "&form=HDRSC2"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    urls = re.findall(r"murl&quot;:&quot;(https?://[^&]+?)&quot;", html)
    if not urls:
        urls = re.findall(r'"murl"\s*:\s*"(https?://[^"]+)"', html)
    out = []
    for u in urls:
        u = u.replace("\\u0026", "&")
        if u not in out:
            out.append(u)
        if len(out) >= n:
            break
    return out


def save(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = resp.read()
    if len(data) < 3000:
        raise RuntimeError("small")
    im = Image.open(io.BytesIO(data)).convert("RGBA")
    w, h = im.size
    ratio = 2 / 3
    if w / h > ratio:
        nw = int(h * ratio)
        left = (w - nw) // 2
        im = im.crop((left, 0, left + nw, h))
    else:
        nh = int(w / ratio)
        top = max(0, (h - nh) // 2)
        im = im.crop((0, top, w, min(h, top + nh)))
    im = im.resize((400, 600), Image.Resampling.LANCZOS)
    im.save(dest, "WEBP", quality=90)
    return hashlib.md5(dest.read_bytes()).hexdigest()


for w, qs in QUERIES.items():
    closed = V44 / f"assets/worlds/{w}/pack-closed.webp"
    openp = V44 / f"assets/worlds/{w}/pack-open.webp"
    closed_h = hashlib.md5(closed.read_bytes()).hexdigest()
    done = False
    for q in qs:
        for url in bing_imgs(q):
            try:
                h = save(url, openp)
                if h != closed_h:
                    print("OK", w, openp.stat().st_size, h[:8])
                    done = True
                    break
                print("skip same", w)
            except Exception as ex:
                print("err", w, type(ex).__name__)
            time.sleep(0.25)
        if done:
            break
        time.sleep(0.3)
    if not done:
        print("FAIL", w)
