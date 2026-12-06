# -*- coding: utf-8 -*-
"""Reliable gear scrape: ALWAYS query with object name + universe. No characters."""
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
CAT_EN = {
    "arme": "weapon",
    "armure": "armor",
    "outil": "item artifact",
    "consommable": "item",
    "relique": "relic artifact",
}
ALIASES = {
    "épée z": "Z-Sword",
    "epee z": "Z-Sword",
    "épée de trunks": "Future Trunks sword",
    "epee de trunks": "Future Trunks sword",
    "bashō-sen": "Bashosen",
    "basho-sen": "Bashosen",
    "bâton de kami": "Power Pole",
    "baton de kami": "Power Pole",
    "bâton magique": "Power Pole",
    "nuage magique": "Flying Nimbus",
    "radar du dragon": "Dragon Radar",
    "senzu": "Senzu Bean",
    "anneau du temps": "Time Ring",
    "uniforme ginyu": "Ginyu Force armor",
    "rumble ball de chopper": "Rumble Ball",
    "uo uo no mi, modèle seiryu": "Uo Uo no Mi Model Seiryu",
    "dragon slayer": "Dragonslayer",
    "armure du berserker": "Berserker Armor",
}
BAD_URL = re.compile(
    r"freepik|shutterstock|gettyimages|istock|depositphotos|ocean.?cleanup|"
    r"alphabet|worksheet|zebra|zeppelin|pixabay|letter-|stock\.adobe|dreamstime|"
    r"wiki/Special:|placeholder|dummy",
    re.I,
)
# Prefer wiki / anime still sources in Bing results
GOOD_HOST = re.compile(
    r"wikia\.nocookie\.net|fandom\.com|static\.wikia|pinimg\.com|imgur\.com|"
    r"myanimelist|anilist|zerochan|anime-planet|comicvine",
    re.I,
)


def safe_filename(eid: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", eid) + ".webp"


def clean_name(name: str) -> str:
    n = (name or "").split("·")[0].strip()
    n = re.sub(r"^(le|la|les|l'|un|une)\s+", "", n, flags=re.I)
    return n.strip()


def series_of(item: dict) -> str:
    uni = str(item.get("universe") or item["id"].split(":")[0]).upper()
    return WORLD_Q.get(uni, uni), uni


def object_label(item: dict) -> str:
    """Human searchable object name (alias preferred). Never a character-only query."""
    name = clean_name(item.get("name") or "")
    alias = ALIASES.get(name.lower())
    return alias or name or item["id"]


def http_json(url: str, timeout=16):
    req = urllib.request.Request(url, headers={"User-Agent": "KIArenaArtBot/1.1 (local rebuild)"})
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


def bing_images(query: str, timeout=14):
    # Force name+universe already in query; add mild negatives
    q = query + " -alphabet -worksheet -stock -freepik -logo -emoji"
    url = "https://www.bing.com/images/search?q=" + urllib.parse.quote(q) + "&form=HDRSC2&first=1"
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
    # Prefer good hosts first
    urls.sort(key=lambda u: (0 if GOOD_HOST.search(u) else 1, u))
    return urls


def fetch_bytes(url: str) -> bytes:
    if BAD_URL.search(url or ""):
        raise RuntimeError("bad url")
    referer = "https://www.fandom.com/" if ("wikia.nocookie.net" in url or "fandom.com" in url) else "https://www.bing.com/"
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
    if len(data) < 2500:
        raise RuntimeError("too small")
    low = data[:16000].lower()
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


def queries_for(item: dict) -> list[str]:
    """Every query includes object name + universe name."""
    series, uni = series_of(item)
    label = object_label(item)
    cat = CAT_EN.get(item.get("category") or "relique", "item")
    wiki = WIKI.get(uni, "")
    qs = [
        f'"{label}" {series}',
        f"{label} {series} {cat}",
        f"{label} {series} anime",
        f"{label} {series} {cat} wiki",
    ]
    if wiki:
        qs.insert(0, f"site:{wiki} {label} {series}")
    # FR original name also paired with universe
    fr = clean_name(item.get("name") or "")
    if fr and fr.lower() != label.lower():
        qs.append(f'"{fr}" {series}')
        qs.append(f"{fr} {series} {cat}")
    # de-dupe preserve order
    out, seen = [], set()
    for q in qs:
        q = re.sub(r"\s+", " ", q).strip()
        if q and q not in seen:
            seen.add(q)
            out.append(q)
    return out


def wiki_titles(item: dict) -> list[str]:
    label = object_label(item)
    titles = [label]
    # strip category words for wiki page guess
    short = re.sub(r"\b(sword|armor|item|artifact|weapon|relic)\b", "", label, flags=re.I).strip()
    if short and short not in titles:
        titles.append(short)
    fr = clean_name(item.get("name") or "")
    if fr and fr not in titles:
        titles.append(fr)
    return titles


def candidate_urls(item: dict) -> list[str]:
    series, uni = series_of(item)
    wiki = WIKI.get(uni, "")
    urls = []
    # 1) Fandom thumbnails for name(+universe context via wiki choice)
    for title in wiki_titles(item):
        thumb = fandom_thumb(wiki, title)
        if not thumb:
            continue
        clean = thumb.split("/revision/")[0] if "/revision/" in thumb else thumb
        for u in (clean, thumb):
            if u not in urls:
                urls.append(u)
    # 2) Bing: every query is name + universe
    for q in queries_for(item):
        try:
            for u in bing_images(q)[:5]:
                if u not in urls:
                    urls.append(u)
        except Exception:
            pass
    return urls


def write_overrides(mapping: dict):
    lines = [
        "/* Auto-scraped gear art — queries always use object name + universe. */",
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
    force = "--force" in __import__("sys").argv
    items = json.loads(NEED.read_text(encoding="utf-8"))
    # Safety: never scrape heroes/characters
    items = [x for x in items if (x.get("category") or "relique") in ("arme", "armure", "outil", "consommable", "relique")]
    mapping = {}
    if OVERRIDES.exists() and not force:
        for m in re.finditer(r'["\']([^"\']+)["\']\s*:\s*["\']([^"\']+)["\']', OVERRIDES.read_text(encoding="utf-8")):
            p = V44 / m.group(2)
            if p.exists() and p.stat().st_size > 5000 and "v51/gear" in m.group(2).replace("\\", "/"):
                mapping[m.group(1)] = m.group(2)

    results = []
    ok = 0
    print(f"SCRAP START n={len(items)} already={len(mapping)} force={force}", flush=True)
    for i, item in enumerate(items):
        eid = item["id"]
        dest_rel = f"assets/v51/gear/{safe_filename(eid)}"
        dest = V44 / dest_rel
        if (not force) and eid in mapping and dest.exists() and dest.stat().st_size > 5000:
            ok += 1
            results.append({"id": eid, "ok": True, "cached": True})
            continue
        series, _ = series_of(item)
        label = object_label(item)
        success = False
        last_err = ""
        for url in candidate_urls(item):
            try:
                size = download(url, dest)
                mapping[eid] = dest_rel.replace("\\", "/")
                mirror_equipment(eid, dest, item.get("universe") or eid.split(":")[0])
                ok += 1
                success = True
                results.append({"id": eid, "ok": True, "url": url, "size": size, "label": label, "series": series})
                print(f"{i+1}/{len(items)} OK [{series}] {label} ({size})", flush=True)
                break
            except Exception as ex:
                last_err = f"{type(ex).__name__}: {ex}"[:160]
                continue
        if not success:
            results.append({"id": eid, "ok": False, "error": last_err or "no image", "name": item.get("name"), "label": label, "series": series})
            print(f"{i+1}/{len(items)} FAIL [{series}] {label} :: {last_err}", flush=True)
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
