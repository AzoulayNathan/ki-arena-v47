# -*- coding: utf-8 -*-
"""Re-scrape equipment with real names + safe filenames; fix OBJECT_ART paths."""
from pathlib import Path
import json, re, time, urllib.parse, urllib.request

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
DEST_DIR = V44 / "assets/v43/objects"
DEST_DIR.mkdir(parents=True, exist_ok=True)

oa_p = V44 / "src/v43/object-art.js"
oa = oa_p.read_text(encoding="utf-8")

# Parse entries with id, name, path, status
entries = []
for m in re.finditer(
    r"['\"]([^'\"]+)['\"]\s*:\s*\{([^}]{0,500})\}",
    oa,
):
    eid = m.group(1)
    body = m.group(2)
    path_m = re.search(r"path\s*:\s*['\"]([^'\"]+)['\"]", body)
    status_m = re.search(r"status\s*:\s*['\"]([^'\"]+)['\"]", body)
    name_m = re.search(r"name\s*:\s*['\"]([^'\"]+)['\"]", body)
    label_m = re.search(r"label\s*:\s*['\"]([^'\"]+)['\"]", body)
    title_m = re.search(r"title\s*:\s*['\"]([^'\"]+)['\"]", body)
    name = (name_m or label_m or title_m)
    entries.append({
        "id": eid,
        "body": body,
        "path": path_m.group(1) if path_m else None,
        "status": status_m.group(1) if status_m else "?",
        "name": name.group(1) if name else None,
        "span": m.span(),
    })

print("entries", len(entries), "with name", sum(1 for e in entries if e["name"]))
# Sample first bodies
(OUT / "_oa_sample.txt").write_text(
    "\n\n".join(f"{e['id']}\n{e['body']}" for e in entries[:8]),
    encoding="utf-8",
)

# Derive readable name from id if missing: DB:db-arme-epee-z -> epee z
WORLD_Q = {
    "DB": "Dragon Ball",
    "HXH": "Hunter x Hunter",
    "NARUTO": "Naruto",
    "ONEPIECE": "One Piece",
    "JOJO": "JoJo",
    "BERSERK": "Berserk",
}


def nice_name(eid: str, name: str | None) -> tuple[str, str]:
    world = eid.split(":")[0] if ":" in eid else "DB"
    series = WORLD_Q.get(world.upper(), world)
    if name and not name.startswith(world) and ":" not in name:
        return name, series
    # from id
    slug = eid.split(":", 1)[-1]
    slug = re.sub(r"^(db|hxh|naruto|onepiece|jojo|berserk)-", "", slug, flags=re.I)
    slug = re.sub(r"-(item|arme|armure|outil|consommable|editorial)$", "", slug)
    slug = slug.replace("-", " ").replace("_", " ")
    # drop category prefixes
    slug = re.sub(
        r"^(arme|armure|outil|consommable|editorial arme|editorial armure|editorial outil)\s+",
        "",
        slug,
        flags=re.I,
    )
    return slug.strip() or eid, series


def safe_filename(eid: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", eid) + ".webp"


def bing_first_image(query: str, timeout=12):
    url = "https://www.bing.com/images/search?q=" + urllib.parse.quote(query) + "&qft=+filterui:photo-transparent&form=HDRSC2"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    for pat in [
        r"murl&quot;:&quot;(https?://[^&]+?)&quot;",
        r'"murl"\s*:\s*"(https?://[^"]+)"',
        r"src=\"(https://tse\d+\.mm\.bing\.net/[^\"]+)\"",
    ]:
        m = re.search(pat, html)
        if m:
            return m.group(1).replace("\\u0026", "&")
    return None


def download(url: str, dest: Path):
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = resp.read()
    if len(data) < 1200:
        raise RuntimeError("too small")
    from PIL import Image
    import io

    im = Image.open(io.BytesIO(data)).convert("RGBA")
    # reject near-solid / tiny useful area by checking variance roughly via extrema
    w, h = im.size
    side = min(w, h)
    left = (w - side) // 2
    top = max(0, int((h - side) * 0.15))
    im = im.crop((left, top, left + side, min(h, top + side)))
    im = im.resize((512, 512), Image.Resampling.LANCZOS)
    im.save(dest, "WEBP", quality=88)
    return dest.stat().st_size


# Build targets: first 60 with readable queries; overwrite bad prior scrapes
targets = []
for e in entries:
    nm, series = nice_name(e["id"], e["name"])
    # skip heroes-looking
    if any(x in e["id"].lower() for x in ["-hero", "personnage"]):
        continue
    cat = "weapon"
    low = e["id"].lower()
    if "armure" in low:
        cat = "armor"
    elif "outil" in low:
        cat = "artifact item"
    elif "consommable" in low or "senzu" in low:
        cat = "consumable food"
    elif "relique" in low:
        cat = "relic artifact"
    q = f"{nm} {series} {cat}"
    dest_rel = f"assets/v43/objects/{safe_filename(e['id'])}"
    targets.append({**e, "query": q, "dest": dest_rel, "nice": nm, "series": series})

# Prefer ones that look like gear
gear_targets = [
    t
    for t in targets
    if any(k in t["id"].lower() for k in ["arme", "armure", "outil", "consommable", "relique"])
]
print("gear targets", len(gear_targets))

# Re-scrape first 50 with good names
results = []
patched = 0
for i, t in enumerate(gear_targets[:50]):
    dest = V44 / t["dest"]
    try:
        q = t["query"].encode("ascii", "ignore").decode("ascii")
        # also try without filter if needed
        img = bing_first_image(q)
        if not img:
            img = bing_first_image(t["nice"] + " " + t["series"] + " anime")
        if not img:
            results.append({**t, "ok": False, "error": "no url"})
            print(i, "FAIL", t["nice"])
            continue
        size = download(img, dest)
        # patch OBJECT_ART path + status
        eid = t["id"]
        pat = re.compile(rf"(['\"]{re.escape(eid)}['\"]\s*:\s*\{{)([^}}]*)(\}})")
        m = pat.search(oa)
        if m:
            body = m.group(2)
            body2 = re.sub(r"path\s*:\s*['\"][^'\"]+['\"]", f"path:'{t['dest']}'", body)
            if "path:" not in body2:
                body2 = body2.rstrip().rstrip(",") + f",path:'{t['dest']}'"
            body2 = re.sub(r"status\s*:\s*['\"][^'\"]+['\"]", "status:'OK'", body2)
            if "status:" not in body2:
                body2 = body2.rstrip().rstrip(",") + ",status:'OK'"
            oa = oa[: m.start()] + m.group(1) + body2 + m.group(3) + oa[m.end() :]
            patched += 1
        results.append({"id": t["id"], "nice": t["nice"], "query": q, "dest": t["dest"], "ok": True, "size": size, "url": img})
        print(i, "OK", t["nice"], size)
        time.sleep(0.28)
    except Exception as ex:
        results.append({"id": t["id"], "nice": t["nice"], "ok": False, "error": str(ex)[:160]})
        print(i, "ERR", t["nice"], type(ex).__name__)

oa_p.write_text(oa, encoding="utf-8")
(OUT / "_rescrape_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
print("rescrape ok", sum(1 for x in results if x.get("ok")), "/", len(results), "patched", patched)
