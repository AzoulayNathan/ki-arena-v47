# -*- coding: utf-8 -*-
"""Scrape ALL gear via Fandom pageimages first, Bing only as fallback."""
from __future__ import annotations
from pathlib import Path
import json, re, time, subprocess, tempfile, urllib.parse, urllib.request

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
OUT.mkdir(parents=True, exist_ok=True)
DEST = V44 / "assets/v51/gear"
DEST.mkdir(parents=True, exist_ok=True)
NEED = OUT / "_need_scrap_gear.json"
OVERRIDES = V44 / "src/v51/gear-art-overrides.js"

WORLD_Q = {
    "DB": "Dragon Ball",
    "HXH": "Hunter x Hunter",
    "NARUTO": "Naruto",
    "ONEPIECE": "One Piece",
    "JOJO": "JoJo Bizarre Adventure",
    "BERSERK": "Berserk",
}
WIKI = {
    "DB": "dragonball.fandom.com",
    "ONEPIECE": "onepiece.fandom.com",
    "NARUTO": "naruto.fandom.com",
    "HXH": "hunterxhunter.fandom.com",
    "JOJO": "jojowiki.com",
    "BERSERK": "berserk.fandom.com",
}
WORLD_FOLDER = {
    "DB": "db", "HXH": "hxh", "NARUTO": "naruto",
    "ONEPIECE": "onepiece", "JOJO": "jojo", "BERSERK": "berserk",
}
# French name / slug fragment → wiki page title
ALIASES = {
    "épée z": "Z-Sword",
    "epee z": "Z-Sword",
    "épée de trunks": "Future Trunks",
    "epee de trunks": "Future Trunks",
    "bashō-sen": "Bashōsen",
    "basho-sen": "Bashosen",
    "bâton de kami": "Power Pole",
    "baton de kami": "Power Pole",
    "bâton magique": "Power Pole",
    "bâton de karin": "Korin",
    "canon de pilaf": "Pilaf",
    "épée de shu": "Shu (Dragon Ball)",
    "fusil de lunch": "Launch",
    "arbalète de mai": "Mai (Dragon Ball)",
    "pistolet de mai": "Mai (Dragon Ball)",
    "katana de yajirobé": "Yajirobe",
    "uniforme ginyu": "Ginyu Force",
    "anneau du temps": "Time Ring",
    "nuage magique": "Flying Nimbus",
    "radar du dragon": "Dragon Radar",
    "senzu": "Senzu Bean",
    "haricots magiques": "Senzu Bean",
    "rumble ball de chopper": "Rumble Ball",
    "uo uo no mi, modèle seiryu": "Uo Uo no Mi, Model Seiryu",
    "uo uo no mi, modele seiryu": "Uo Uo no Mi, Model Seiryu",
    "poudre de fumée de morel": "Smoke Troopers",
    "soin de kabuto": "Kabuto Yakushi",
    "cachet de kankurō": "Kankuro",
    "cachet de kankuro": "Kankuro",
    "lance de charlotte cracker": "Charlotte Cracker",
    "baume de la planète yardrat": "Yardrat",
    "corde du relais": "Power Pole",
    "balise de l’élan": "Dragon Radar",
    "balise de l'elan": "Dragon Radar",
    "balise de la riposte": "Dragon Radar",
    "bâton du rempart": "Power Pole",
    "baton du rempart": "Power Pole",
    "tonfa du rempart": "Tonfa",
    "jambières du relais": "Weighted clothing",
    "épaulières de la riposte": "Battle Armor",
    "arc du relais": "Bow",
    "renversement de garde du port · dernier ressort": "Barrier",
}
BAD_URL = re.compile(
    r"freepik|shutterstock|gettyimages|istock|depositphotos|ocean.?cleanup|alphabet|worksheet|zebra|zeppelin",
    re.I,
)


def safe_filename(eid: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", eid) + ".webp"


def http_json(url: str, timeout=16):
    req = urllib.request.Request(url, headers={"User-Agent": "KIArenaArtBot/1.0 (local rebuild)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def fandom_thumb(wiki: str, title: str):
    if not wiki or not title:
        return None
    api = (
        f"https://{wiki}/api.php?action=query&titles={urllib.parse.quote(title)}"
        f"&prop=pageimages&format=json&pithumbsize=1200&redirects=1"
    )
    try:
        data = http_json(api)
    except Exception:
        return None
    for p in data.get("query", {}).get("pages", {}).values():
        if int(p.get("pageid") or 0) < 0:
            continue
        src = (p.get("thumbnail") or {}).get("source")
        if src and not BAD_URL.search(src):
            return src
    return None


def bing_images(query: str, timeout=12):
    url = "https://www.bing.com/images/search?q=" + urllib.parse.quote(query) + "&form=HDRSC2&first=1"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    urls = []
    for pat in [
        r"murl&quot;:&quot;(https?://[^&]+?)&quot;",
        r'"murl"\s*:\s*"(https?://[^"]+)"',
    ]:
        for m in re.finditer(pat, html):
            u = m.group(1).replace("\\u0026", "&")
            if u not in urls and not BAD_URL.search(u):
                urls.append(u)
    return urls


def fetch_bytes(url: str) -> bytes:
    """Prefer curl.exe (Wikia CDN blocks bare urllib with 403)."""
    if BAD_URL.search(url or ""):
        raise RuntimeError("bad url")
    referer = "https://dragonball.fandom.com/" if ("wikia.nocookie.net" in url or "fandom.com" in url) else "https://www.bing.com/"
    with tempfile.NamedTemporaryFile(delete=False, suffix=".img") as tmp:
        tmp_path = Path(tmp.name)
    try:
        cmd = [
            "curl.exe", "-L", "--fail", "--silent", "--show-error",
            "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "-e", referer,
            "--connect-timeout", "20",
            "--max-time", "45",
            "-o", str(tmp_path),
            url,
        ]
        subprocess.run(cmd, check=True)
        data = tmp_path.read_bytes()
    finally:
        try:
            tmp_path.unlink(missing_ok=True)
        except Exception:
            pass
    if len(data) < 2000:
        raise RuntimeError("too small")
    low = data[:12000].lower()
    if b"freepik" in low or b"shutterstock" in low or b"alphabet a-z" in low:
        raise RuntimeError("stock")
    return data


def download(url: str, dest: Path):
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = fetch_bytes(url)
    from PIL import Image
    import io

    im = Image.open(io.BytesIO(data)).convert("RGBA")
    extrema = im.getextrema()
    spreads = [mx - mn for mn, mx in extrema[:3]]
    if max(spreads) < 18:
        raise RuntimeError("near solid")
    w, h = im.size
    target_ratio = 2 / 3
    if w / max(h, 1) > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        im = im.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = max(0, (h - new_h) // 6)
        im = im.crop((0, top, w, min(h, top + new_h)))
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
        w, h = im.size
        if w / max(h, 1) > target_ratio:
            new_w = int(h * target_ratio)
            left = (w - new_w) // 2
            im = im.crop((left, 0, left + new_w, h))
        else:
            new_h = int(w / target_ratio)
            top = max(0, (h - new_h) // 5)
            im = im.crop((0, top, w, min(h, top + new_h)))
    im = im.resize((640, 960), Image.Resampling.LANCZOS)
    im.save(dest, "WEBP", quality=90)
    return dest.stat().st_size


def wiki_titles(item: dict) -> list[str]:
    name = (item.get("name") or "").split("·")[0].strip()
    name = re.sub(r"^(le|la|les|l'|un|une)\s+", "", name, flags=re.I)
    titles = []
    alias = ALIASES.get(name.lower())
    if alias:
        titles.append(alias)
    # from slug: db-arme-epee-z -> epee z
    slug = item["id"].split(":", 1)[-1]
    slug = re.sub(r"^(db|hxh|naruto|onepiece|jojo|berserk)-", "", slug, flags=re.I)
    slug = re.sub(r"^(arme|armure|outil|consommable|editorial)-", "", slug, flags=re.I)
    slug = slug.replace("-", " ").strip()
    if slug:
        titles.append(slug.title())
    if name and name not in titles:
        titles.append(name)
    # de-dupe
    out = []
    for t in titles:
        if t and t not in out:
            out.append(t)
    return out


def candidate_urls(item: dict) -> list[str]:
    uni = str(item.get("universe") or item["id"].split(":")[0]).upper()
    wiki = WIKI.get(uni, "")
    series = WORLD_Q.get(uni, uni)
    urls = []
    for title in wiki_titles(item):
        thumb = fandom_thumb(wiki, title)
        if thumb and thumb not in urls:
            # Prefer clean CDN path without revision query when possible
            clean = thumb.split("/revision/")[0] if "/revision/" in thumb else thumb
            urls.append(clean)
            if thumb != clean:
                urls.append(thumb)
    name = (item.get("name") or "").split("·")[0].strip()
    alias = ALIASES.get(name.lower()) or name
    for q in [
        f"{alias} {series} anime screenshot",
        f"{alias} {series} wiki",
    ]:
        try:
            for u in bing_images(q)[:4]:
                if "pixabay" in u or "letter-" in u:
                    continue
                if u not in urls:
                    urls.append(u)
        except Exception:
            pass
    return urls


def write_overrides(mapping: dict):
    lines = [
        "/* Auto-scraped gear art — Fandom/Bing, no Freepik/ORIGINAL stubs. */",
        "export const GEAR_ART_OVERRIDES = {",
    ]
    for eid, path in sorted(mapping.items()):
        lines.append(f"  {json.dumps(eid)}: {json.dumps(path)},")
    lines.append("};")
    lines.append("")
    OVERRIDES.write_text("\n".join(lines), encoding="utf-8")


def mirror_equipment(eid: str, src: Path, universe: str):
    folder = WORLD_FOLDER.get(str(universe).upper(), str(universe).lower())
    slug = eid.split(":", 1)[-1]
    dest = V44 / "assets" / "equipment" / folder / f"{slug}.webp"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(src.read_bytes())


def main():
    items = json.loads(NEED.read_text(encoding="utf-8"))
    mapping = {}
    if OVERRIDES.exists():
        for m in re.finditer(r'["\']([^"\']+)["\']\s*:\s*["\']([^"\']+)["\']', OVERRIDES.read_text(encoding="utf-8")):
            p = V44 / m.group(2)
            if p.exists() and p.stat().st_size > 5000 and "v51/gear" in m.group(2).replace("\\", "/"):
                mapping[m.group(1)] = m.group(2)

    results = []
    ok = 0
    print(f"SCRAP START n={len(items)} already={len(mapping)}", flush=True)
    for i, item in enumerate(items):
        eid = item["id"]
        dest_rel = f"assets/v51/gear/{safe_filename(eid)}"
        dest = V44 / dest_rel
        if eid in mapping and dest.exists() and dest.stat().st_size > 5000:
            ok += 1
            results.append({"id": eid, "ok": True, "cached": True})
            continue
        success = False
        last_err = ""
        for url in candidate_urls(item):
            try:
                size = download(url, dest)
                mapping[eid] = dest_rel.replace("\\", "/")
                mirror_equipment(eid, dest, item.get("universe") or eid.split(":")[0])
                ok += 1
                success = True
                results.append({"id": eid, "ok": True, "url": url, "size": size})
                print(f"{i+1}/{len(items)} OK {item.get('name')} ({size})", flush=True)
                break
            except Exception as ex:
                last_err = f"{type(ex).__name__}: {ex}"[:160]
                continue
        if not success:
            results.append({"id": eid, "ok": False, "error": last_err or "no image", "name": item.get("name")})
            print(f"{i+1}/{len(items)} FAIL {item.get('name')} :: {last_err}", flush=True)
        if (i + 1) % 12 == 0:
            write_overrides(mapping)
            (OUT / "_scrap_missing_progress.json").write_text(
                json.dumps({"ok": ok, "done": i + 1, "total": len(items)}, indent=2),
                encoding="utf-8",
            )
        time.sleep(0.12)

    write_overrides(mapping)
    (OUT / "_scrap_missing_final.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"DONE ok={ok}/{len(items)} overrides={len(mapping)}", flush=True)


if __name__ == "__main__":
    main()
