# -*- coding: utf-8 -*-
from pathlib import Path
import json, re, time, urllib.parse, urllib.request, subprocess, hashlib

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"

# --- engine rewardOffers ---
eng_p = V44 / "src/v40/engine.js"
eng = eng_p.read_text(encoding="utf-8")
i = eng.find("function rewardOffers")
(OUT / "_rewardOffers.js").write_text(eng[i : i + 1200] if i >= 0 else "MISS", encoding="utf-8")
print("rewardOffers", i)

# Ensure combat victory grants gold then heal|relic choice
# Find where rewards are set after combat
for pat in ["rewardStage", "rewardOffers(", "phase='reward'", "coins+="]:
    print(pat, eng.count(pat))

m = re.search(r"rewardOffers\(r,'relic'\)|rewardOffers\(r,\"relic\"\)", eng)
print("relic call", m.group(0) if m else None)

# Auto gold before relic stage
# Find victory / end combat transition
m = re.search(r"phase='reward'[^;]{0,120}", eng)
print("phase reward samples:")
for m in re.finditer(r".{0,80}phase='reward'.{0,100}", eng):
    print(" ", m.group(0)[:160])

# If relic stage doesn't auto-add coins, inject
# Look for rewardStage=2
if "rewardStage=2" in eng and "coins+=45" not in eng and "coins+= 45" not in eng:
    # find where rewardStage=2 is set
    eng2 = eng
    # Common pattern: r.rewards=rewardOffers(r,'relic');r.rewardStage=2
    old = "r.rewards=rewardOffers(r,'relic');r.rewardStage=2"
    if old in eng2:
        eng2 = eng2.replace(
            old,
            "r.coins+=45+10*r.act;r.rewards=rewardOffers(r,'relic');r.rewardStage=2",
        )
        print("injected auto gold on relic stage")
    else:
        # try variants
        for m in re.finditer(r"rewardOffers\(r,'relic'\)", eng2):
            ctx = eng2[m.start() - 80 : m.start() + 80]
            print("ctx", ctx)
        # inject at function start of relic kind
        old2 = "if(kind==='relic')"
        # already have return relic?... from earlier fix
        # Find after combat win
        old3 = "r.rewardStage=2;r.phase='reward'"
        if old3 in eng2 and "coins+=45" not in eng2[eng2.find(old3) - 60 : eng2.find(old3) + 40]:
            eng2 = eng2.replace(old3, "r.coins+=45+10*r.act;r.rewardStage=2;r.phase='reward'", 1)
            print("injected gold near rewardStage=2")
    if eng2 != eng:
        eng_p.write_text(eng2, encoding="utf-8")
        eng = eng2

# Also when transitioning to stage 2 from chooseReward
m = re.search(r"rewardStage\+\+|rewardStage=2|chooseReward", eng)
print("choose", [x.group(0) for x in re.finditer(r"function chooseReward|rewardStage", eng)][:10])
i = eng.find("function chooseReward")
(OUT / "_chooseReward.js").write_text(eng[i : i + 900] if i >= 0 else "MISS", encoding="utf-8")

# --- continue scrap remaining missing (next 80) ---
queue = json.loads((OUT / "_scrape_queue.json").read_text(encoding="utf-8"))
prev = json.loads((OUT / "_scrap_results.json").read_text(encoding="utf-8"))
done_ids = {x["id"] for x in prev if x.get("ok")}
targets = [r for r in queue if r["kind"] == "equip" and r["id"] not in done_ids][40:100]
print("continue scrap targets", len(targets))


def bing_first_image(query: str, timeout=12):
    url = "https://www.bing.com/images/search?q=" + urllib.parse.quote(query) + "&form=HDRSC2&first=1"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept-Language": "fr-FR,fr;q=0.9",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    m = re.search(r"murl&quot;:&quot;(https?://[^&]+?)&quot;", html)
    if not m:
        m = re.search(r'"murl"\s*:\s*"(https?://[^"]+)"', html)
    if not m:
        m = re.search(r"src=\"(https://tse\d+\.mm\.bing\.net/[^\"]+)\"", html)
    return m.group(1).replace("\\u0026", "&") if m else None


def download(url: str, dest: Path):
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = resp.read()
    if len(data) < 800:
        raise RuntimeError("too small")
    try:
        from PIL import Image
        import io

        im = Image.open(io.BytesIO(data)).convert("RGBA")
        w, h = im.size
        side = min(w, h)
        left = (w - side) // 2
        top = max(0, (h - side) // 2 - side // 10)
        im = im.crop((left, top, left + side, min(h, top + side)))
        im = im.resize((512, 512), Image.Resampling.LANCZOS)
        im.save(dest, "WEBP", quality=88)
    except Exception:
        dest.write_bytes(data)
    return dest.stat().st_size


results = list(prev)
oa_p = V44 / "src/v43/object-art.js"
oa = oa_p.read_text(encoding="utf-8")
for i, r in enumerate(targets):
    dest = V44 / r["dest"]
    try:
        # ascii-safe query
        q = r["query"].encode("ascii", "ignore").decode("ascii")
        img = bing_first_image(q)
        if not img:
            results.append({**r, "ok": False, "error": "no url"})
            print(i, "FAIL", r["id"])
            continue
        size = download(img, dest)
        results.append({**r, "ok": True, "url": img, "size": size})
        print(i, "OK", r["id"], size)
        eid = r["id"]
        pat = re.compile(rf"(['\"]{re.escape(eid)}['\"]\s*:\s*\{{)([^}}]*)(\}})")
        m = pat.search(oa)
        if m:
            body = m.group(2)
            body2 = re.sub(r"status\s*:\s*['\"][^'\"]+['\"]", "status:'OK'", body)
            if "status:" not in body2:
                body2 = body2.rstrip().rstrip(",") + ",status:'OK'"
            oa = oa[: m.start()] + m.group(1) + body2 + m.group(3) + oa[m.end() :]
        time.sleep(0.3)
    except Exception as ex:
        results.append({**r, "ok": False, "error": str(ex)[:160]})
        print(i, "ERR", r["id"], type(ex).__name__)

(OUT / "_scrap_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
oa_p.write_text(oa, encoding="utf-8")
print("total scrap ok", sum(1 for x in results if x.get("ok")), "/", len(results))

# --- wire gear art to real images in card markup if still SVG-only ---
cards = (V44 / "src/v21/cards.js").read_text(encoding="utf-8")
(OUT / "_cards21_snip.js").write_text(cards[:2500], encoding="utf-8")
print("gearArt/object in cards21", "gearArt" in cards, "object-art" in cards, "equipment" in cards)

app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
print("gearArt40 in app", "gearArt40" in app, "gearSvg" in app)

# Ensure cardMarkup uses image path for gear
# Check import of art in cards.js
print("cards imports", cards[:300])
