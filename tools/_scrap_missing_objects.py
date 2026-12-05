# -*- coding: utf-8 -*-
"""Build missing object list + Google Images scraper for crates/equipment."""
from pathlib import Path
import json, re, time, hashlib, urllib.parse, urllib.request

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
OUT.mkdir(parents=True, exist_ok=True)
ASSETS = V44 / "assets/v43/objects"
ASSETS.mkdir(parents=True, exist_ok=True)

# Load OBJECT_ART
oa = (V44 / "src/v43/object-art.js").read_text(encoding="utf-8")
# Extract entries: id: {path, status} or similar
entries = {}
for m in re.finditer(
    r"['\"]([^'\"]+)['\"]\s*:\s*\{([^}]{0,400})\}",
    oa,
):
    eid = m.group(1)
    body = m.group(2)
    path_m = re.search(r"path\s*:\s*['\"]([^'\"]+)['\"]", body)
    status_m = re.search(r"status\s*:\s*['\"]([^'\"]+)['\"]", body)
    name_m = re.search(r"name\s*:\s*['\"]([^'\"]+)['\"]", body)
    entries[eid] = {
        "path": path_m.group(1) if path_m else None,
        "status": status_m.group(1) if status_m else "?",
        "name": name_m.group(1) if name_m else eid,
    }

print("OBJECT_ART entries", len(entries))
missing = []
for eid, e in entries.items():
    p = V44 / e["path"] if e["path"] else None
    ok = p and p.exists() and p.stat().st_size > 1500
    if e["status"] in ("MISSING", "PLACEHOLDER", "STUB") or not ok:
        missing.append({**e, "id": eid, "exists": bool(p and p.exists()), "size": p.stat().st_size if p and p.exists() else 0})

print("missing/bad", len(missing))
(OUT / "_missing_objects.json").write_text(json.dumps(missing[:800], indent=2, ensure_ascii=False), encoding="utf-8")

# Also scan survival data for items without art
# World pack names for crate scrap
WORLD_CRATES = [
    ("db", "Dragon Ball booster pack card game", "assets/worlds/db"),
    ("hxh", "Hunter x Hunter card booster pack", "assets/worlds/hxh"),
    ("naruto", "Naruto card booster pack", "assets/worlds/naruto"),
    ("onepiece", "One Piece card booster pack", "assets/worlds/onepiece"),
    ("jojo", "JoJo Bizarre Adventure card booster pack", "assets/worlds/jojo"),
    ("berserk", "Berserk manga card booster pack", "assets/worlds/berserk"),
]

# Build scrape queue CSV
rows = []
for wid, q, folder in WORLD_CRATES:
    rows.append({"id": f"crate-{wid}", "name": f"Pack {wid}", "query": q, "dest": f"{folder}/pack-closed.webp", "kind": "crate"})
    rows.append({"id": f"crate-open-{wid}", "name": f"Pack open {wid}", "query": q + " open", "dest": f"{folder}/pack-open.webp", "kind": "crate-open"})

for e in missing[:120]:
    q = f"{e['name']} anime item weapon artifact transparent"
    dest = e["path"] or f"assets/v43/objects/{e['id']}.webp"
    rows.append({"id": e["id"], "name": e["name"], "query": q, "dest": dest, "kind": "equip"})

(OUT / "_scrape_queue.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
print("scrape queue", len(rows))

# Attempt Google Images scrape via duckduckgo/bing HTML (no API key)
# Prefer a lightweight approach: Bing image search HTML imgurl


def bing_first_image(query: str, timeout=12):
    url = "https://www.bing.com/images/search?q=" + urllib.parse.quote(query) + "&form=HDRSC2&first=1"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    # murl in Bing JSON blobs
    m = re.search(r"murl&quot;:&quot;(https?://[^&]+?)&quot;", html)
    if not m:
        m = re.search(r'"murl"\s*:\s*"(https?://[^"]+)"', html)
    if not m:
        m = re.search(r"src=\"(https://tse\d+\.mm\.bing\.net/[^\"]+)\"", html)
    return m.group(1).replace("\\u0026", "&") if m else None


def download(url: str, dest: Path):
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = resp.read()
    if len(data) < 800:
        raise RuntimeError("too small")
    # Convert to webp if pillow available, else save raw
    try:
        from PIL import Image
        import io

        im = Image.open(io.BytesIO(data)).convert("RGBA")
        # uniformize: center crop to portrait-ish for packs, square-ish for items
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


# Scrap: packs already unique - skip crates if good. Focus missing equip.
# Limit to first 40 missing equips + verify any pack under 5kb
results = []
targets = [r for r in rows if r["kind"] == "equip"][:40]
# Also re-check packs under threshold
for r in rows:
    if r["kind"].startswith("crate"):
        p = V44 / r["dest"]
        if (not p.exists()) or p.stat().st_size < 3000:
            targets.append(r)

print("targets to scrap", len(targets))

for i, r in enumerate(targets):
    dest = V44 / r["dest"]
    try:
        img = bing_first_image(r["query"])
        if not img:
            results.append({**r, "ok": False, "error": "no image url"})
            print(i, "FAIL no url", r["id"])
            continue
        size = download(img, dest)
        results.append({**r, "ok": True, "url": img, "size": size})
        print(i, "OK", r["id"], size)
        # update OBJECT_ART status if equip
        time.sleep(0.35)
    except Exception as ex:
        results.append({**r, "ok": False, "error": str(ex)[:160]})
        print(i, "ERR", r["id"], ex)

(OUT / "_scrap_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
ok_n = sum(1 for x in results if x.get("ok"))
print("scrap done", ok_n, "/", len(results))

# Patch OBJECT_ART statuses for successful downloads
if ok_n:
    for r in results:
        if not r.get("ok") or r.get("kind") != "equip":
            continue
        eid = r["id"]
        # set status OK in object-art.js if present
        pat = re.compile(rf"(['\"]{re.escape(eid)}['\"]\s*:\s*\{{)([^}}]*)(\}})")
        m = pat.search(oa)
        if m:
            body = m.group(2)
            body2 = re.sub(r"status\s*:\s*['\"][^'\"]+['\"]", "status:'OK'", body)
            if "status:" not in body2:
                body2 = body2.rstrip().rstrip(",") + ",status:'OK'"
            if r.get("dest") and "path:" in body2:
                body2 = re.sub(r"path\s*:\s*['\"][^'\"]+['\"]", f"path:'{r['dest'].replace(chr(92),'/')}'", body2)
            oa = oa[: m.start()] + m.group(1) + body2 + m.group(3) + oa[m.end() :]
    (V44 / "src/v43/object-art.js").write_text(oa, encoding="utf-8")
    print("object-art patched")
