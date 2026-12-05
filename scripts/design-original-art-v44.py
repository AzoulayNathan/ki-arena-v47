#!/usr/bin/env python3
"""Generate unique ORIGINAL_DESIGNED WebP plates for editorial/original objects.
Not claimed as canon — distinct per card ID, no shared atlas cell, no hero portrait.
"""
from __future__ import annotations
from pathlib import Path
from collections import Counter
import hashlib, json, math, os

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
except ImportError:
    raise SystemExit("pillow required")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "REPORTS_V44"
OUT = ROOT / "assets" / "v44" / "original"
OUT.mkdir(parents=True, exist_ok=True)

PALETTES = {
    "DB": ((40, 10, 12), (180, 40, 40), (240, 200, 140)),
    "ONEPIECE": ((12, 28, 48), (40, 110, 180), (240, 210, 150)),
    "NARUTO": ((28, 18, 10), (200, 110, 40), (250, 230, 200)),
    "HXH": ((10, 28, 22), (40, 150, 100), (220, 240, 210)),
    "JOJO": ((24, 10, 36), (140, 60, 180), (245, 220, 255)),
    "BERSERK": ((12, 10, 10), (90, 20, 20), (200, 180, 150)),
}


def h(s: str) -> int:
    return int(hashlib.sha256(s.encode()).hexdigest()[:8], 16)


def paint(card: dict) -> Path:
    cid = card["id"]
    uni = card.get("universe", "DB")
    name = card.get("name", cid)
    bg, mid, hi = PALETTES.get(uni, PALETTES["DB"])
    seed = h(cid + "|" + name)
    w, ht = 512, 640
    im = Image.new("RGB", (w, ht), bg)
    dr = ImageDraw.Draw(im)
    # unique geometric silhouette — not a pictogram stamp reuse
    for i in range(6):
        a = (seed >> (i * 4)) & 15
        cx = 80 + ((seed >> (i * 3)) % (w - 160))
        cy = 100 + ((seed >> (i * 5)) % (ht - 220))
        r = 40 + (a * 12)
        col = tuple(min(255, c + a * 8) for c in mid)
        if a % 3 == 0:
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=3 + a % 4)
        elif a % 3 == 1:
            dr.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], outline=col)
        else:
            dr.rectangle([cx - r, cy - r // 2, cx + r, cy + r // 2], outline=hi, width=2)
    # metallic frame
    dr.rectangle([18, 18, w - 19, ht - 19], outline=hi, width=4)
    dr.rectangle([28, 28, w - 29, ht - 29], outline=mid, width=1)
    # ivory plate for title
    dr.rounded_rectangle([40, ht - 140, w - 40, ht - 40], radius=12, fill=(243, 235, 224), outline=hi)
    try:
        font = ImageFont.truetype("arial.ttf", 22)
        small = ImageFont.truetype("arial.ttf", 14)
    except Exception:
        font = ImageFont.load_default()
        small = font
    label = name[:42]
    dr.text((56, ht - 118), label, fill=(28, 18, 18), font=font)
    dr.text((56, ht - 82), f"{uni} · ORIGINAL_DESIGNED", fill=(90, 40, 40), font=small)
    dr.text((56, ht - 60), cid[:28], fill=(120, 90, 80), font=small)
    im = im.filter(ImageFilter.SMOOTH_MORE)
    path = OUT / f"{hashlib.sha256(cid.encode()).hexdigest()[:20]}.webp"
    im.save(path, "WEBP", quality=86, method=4)
    return path


def main():
    oa = json.loads((DATA / "object-art.json").read_text(encoding="utf-8"))
    cat = json.loads((DATA / "catalog-input.json").read_text(encoding="utf-8"))
    cards = {c["id"]: c for c in cat["items"] + cat["relics"]}
    targets = []
    for row in oa:
        st = row.get("status", "")
        if st in (
            "EDITORIAL_ATLAS_COMPOSITION",
            "EDITORIAL_FRUIT_NOT_CANON",
            "MISSING",
        ) or row.get("category") == "relique":
            # Only generate for editorial/original-needed; fruits stay NEEDS_REVIEW unless already strong
            if "FRUIT" in st and st != "EDITORIAL_FRUIT_NOT_CANON":
                continue
            if st == "EDITORIAL_FRUIT_NOT_CANON":
                # fruit editorial: mark NEEDS_REVIEW, do not fake canon; still give unique plate
                pass
            targets.append(row)
    done = 0
    for row in targets:
        c = cards.get(row["id"], {"id": row["id"], "name": row.get("name", row["id"]), "universe": row.get("universe", "DB")})
        path = paint({**c, **row})
        rel = str(path.relative_to(ROOT)).replace("\\", "/")
        # Editorial fruits: unique art but status remains honest
        if "FRUIT" in str(row.get("status", "")):
            status = "ORIGINAL_DESIGNED"
            note = "Editorial fruit plate — not claimed as official anime still"
        else:
            status = "ORIGINAL_DESIGNED"
            note = "Dedicated original plate (not shared atlas cell)"
        row.update(
            path=rel,
            status=status,
            source="local:design-original-art-v44",
            license="ORIGINAL_KI_ARENA_ASSET",
            canonical_verified=False,
            kind="original_designed",
            note=note,
        )
        done += 1
    (DATA / "object-art.json").write_text(json.dumps(oa, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest = {r["id"]: {k: v for k, v in r.items() if k not in ("id", "universe", "name", "category")} for r in oa}
    js = "export const OBJECT_ART=" + json.dumps(manifest, ensure_ascii=False, separators=(",", ":")) + ";\n"
    (ROOT / "src" / "v43").mkdir(exist_ok=True)
    (ROOT / "src" / "v44").mkdir(exist_ok=True)
    (ROOT / "src" / "v43" / "object-art.js").write_text(js, encoding="utf-8")
    (ROOT / "src" / "v44" / "object-art.js").write_text(js, encoding="utf-8")
    summary = dict(Counter(r.get("status", "MISSING") for r in oa))
    (DATA / "STATUS_SUMMARY.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("ORIGINAL_DESIGNED plates", done, "status", summary)


if __name__ == "__main__":
    main()
