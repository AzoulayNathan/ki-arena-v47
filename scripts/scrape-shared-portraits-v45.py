#!/usr/bin/env python3
"""Overwrite shared/undifferentiated hero portraits via Fandom + Bing fallback.
Targets reports/shared_heroes_todo_v45.csv produced by the V45 art audit.
"""
from __future__ import annotations
import argparse, csv, hashlib, io, re, time, urllib.parse
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
TODO = ROOT / "reports/shared_heroes_todo_v45.csv"
REPORT = ROOT / "reports/scrape_shared_portraits_v45.csv"

FANDOM = {
    "DB": ("https://dragonball.fandom.com/api.php", "https://dragonball.fandom.com/"),
    "ONEPIECE": ("https://onepiece.fandom.com/api.php", "https://onepiece.fandom.com/"),
    "NARUTO": ("https://naruto.fandom.com/api.php", "https://naruto.fandom.com/"),
    "HXH": ("https://hunterxhunter.fandom.com/api.php", "https://hunterxhunter.fandom.com/"),
    "JOJO": ("https://jojowiki.com/api.php", "https://jojowiki.com/"),
    "BERSERK": ("https://berserk.fandom.com/api.php", "https://berserk.fandom.com/"),
}
BAD = ("r.bing.com", "favicon", "logo", "sprite", "vecteezy", "shutterstock", "dreamstime", "alamy", "getty")
GOOD = ("static.wikia", "fandom.com", "jojowiki", "wikimedia", "imgur", "bp.blogspot", "googleusercontent", "narutopedia", "onepiece")


def log(m):
    print(m, flush=True)


def session():
    import requests

    s = requests.Session()
    s.headers.update({"User-Agent": "KI-Arena-local-art-fix/45 (portrait differentiation)"})
    return s


def http_get(s, url, referer=None, timeout=20):
    h = {"Referer": referer} if referer else None
    r = s.get(url, headers=h, timeout=timeout)
    r.raise_for_status()
    return r


def md5_bytes(b: bytes) -> str:
    return hashlib.md5(b).hexdigest()


def save_webp(raw: bytes, out: Path) -> str:
    from PIL import Image, ImageOps

    im = Image.open(io.BytesIO(raw))
    im.load()
    im = ImageOps.exif_transpose(im).convert("RGB")
    if min(im.size) < 120:
        raise ValueError("too small")
    im.thumbnail((768, 960), Image.Resampling.LANCZOS)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.webp")
    im.save(tmp, "WEBP", quality=88, method=4)
    digest = md5_bytes(tmp.read_bytes())
    tmp.replace(out)
    return digest


def fandom_image(s, api, site, name: str):
    r = s.get(
        api,
        params={
            "action": "query",
            "format": "json",
            "formatversion": 2,
            "list": "search",
            "srsearch": name,
            "srlimit": 5,
            "srnamespace": 0,
        },
        timeout=15,
    )
    r.raise_for_status()
    hits = r.json().get("query", {}).get("search", [])
    if not hits:
        return None
    title = hits[0]["title"]
    r2 = s.get(
        api,
        params={
            "action": "query",
            "format": "json",
            "formatversion": 2,
            "titles": title,
            "prop": "pageimages",
            "piprop": "original|thumbnail",
            "pithumbsize": 800,
        },
        timeout=15,
    )
    r2.raise_for_status()
    pages = r2.json().get("query", {}).get("pages", [])
    if not pages:
        return None
    p = pages[0]
    url = (p.get("original") or {}).get("source") or (p.get("thumbnail") or {}).get("source")
    return (url, title) if url else None


def bing_urls(s, query: str, limit=8):
    url = "https://www.bing.com/images/search?" + urllib.parse.urlencode({"q": query, "form": "HDRSC2"})
    html = http_get(s, url, referer="https://www.bing.com/").text
    found = re.findall(r"murl&quot;:&quot;([^&]+)", html)
    found += re.findall(r'"murl"\s*:\s*"([^"]+)"', html)
    out = []
    for u in found:
        u = urllib.parse.unquote(u).replace("\\u0026", "&")
        low = u.lower()
        if any(b in low for b in BAD):
            continue
        if u not in out:
            out.append(u)
        if len(out) >= limit:
            break
    return out


def queries(row):
    name = row.get("name") or ""
    uni = row.get("universe") or ""
    # strip form noise lightly
    base = re.split(r"[—\-–(]", name)[0].strip() or name
    qs = [
        f'{name} {uni} anime character',
        f'"{base}" {uni} portrait',
        f"{base} official art",
        f"{name} wiki",
    ]
    seen, out = set(), []
    for q in qs:
        q = " ".join(q.split())
        if q and q not in seen:
            seen.add(q)
            out.append(q)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--delay", type=float, default=0.65)
    ap.add_argument("--world", action="append", default=[])
    ap.add_argument("--force-bing", action="store_true")
    args = ap.parse_args()

    rows = list(csv.DictReader(TODO.open(encoding="utf-8-sig"), delimiter=";"))
    if args.world:
        rows = [r for r in rows if r["universe"] in args.world]
    rows = rows[args.start :]
    if args.limit:
        rows = rows[: args.limit]
    log(f"scrape shared portraits: {len(rows)}")

    s = session()
    # seed avoid hashes per current shared groups
    by_hash = defaultdict(list)
    for r in csv.DictReader(TODO.open(encoding="utf-8-sig"), delimiter=";"):
        by_hash[r.get("md5") or ""].append(r["id"])
    avoid_global = {h for h, ids in by_hash.items() if h and len(ids) > 1}
    used = set(avoid_global)

    report = []
    for i, row in enumerate(rows, 1):
        out = ROOT / row["path"]
        old_md5 = row.get("md5") or ""
        rec = {"id": row["id"], "universe": row["universe"], "name": row["name"], "path": row["path"], "status": "error", "source": "", "error": ""}
        candidates = []
        try:
            if not args.force_bing and row["universe"] in FANDOM:
                api, site = FANDOM[row["universe"]]
                for term in [row["name"], re.split(r"[—\-–(]", row["name"])[0].strip()]:
                    try:
                        got = fandom_image(s, api, site, term)
                        if got and got[0]:
                            candidates.append(("fandom", got[0], site))
                            break
                    except Exception as e:
                        rec["error"] = f"fandom:{e}"[:120]
            for q in queries(row)[:3]:
                try:
                    for u in bing_urls(s, q, 8):
                        candidates.append(("bing", u, "https://www.bing.com/"))
                except Exception as e:
                    rec["error"] = (rec.get("error") or "") + f"|bing:{e}"[:80]
            # prefer good hosts
            uniq, seen = [], set()
            for src, url, ref in candidates:
                if url in seen:
                    continue
                seen.add(url)
                uniq.append((src, url, ref))
            uniq.sort(key=lambda t: (0 if any(h in t[1].lower() for h in GOOD) else 1, 0 if t[0] == "fandom" else 1))

            saved = False
            for src, url, ref in uniq[:12]:
                try:
                    raw = http_get(s, url, referer=ref, timeout=20).content
                    if len(raw) < 1500:
                        continue
                    digest = save_webp(raw, out)
                    if digest in used and digest != old_md5:
                        # don't keep another shared duplicate
                        continue
                    used.add(digest)
                    rec.update(status="saved", source=f"{src}:{url[:160]}", error="")
                    saved = True
                    break
                except Exception as e:
                    rec["error"] = str(e)[:160]
            if not saved and rec["status"] != "saved":
                rec["status"] = "no_image"
        except Exception as e:
            rec["status"] = "error"
            rec["error"] = str(e)[:180]
        report.append(rec)
        log(f"[{i}/{len(rows)}] {rec['status']} {rec['id']} {rec.get('error','')[:60]}")
        time.sleep(args.delay)

    with REPORT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "universe", "name", "path", "status", "source", "error"], delimiter=";")
        w.writeheader()
        w.writerows(report)
    from collections import Counter

    log(dict(Counter(r["status"] for r in report)))
    log(f"report {REPORT}")


if __name__ == "__main__":
    main()
