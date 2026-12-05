# -*- coding: utf-8 -*-
"""Reuse non-character equipment art from older builds; fill gaps from local caches / wiki manifests (no Google)."""
from __future__ import annotations
import json
import re
import shutil
import urllib.parse
import urllib.request
from pathlib import Path

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
DL = Path(r"C:\Users\User\Downloads")
REPORT = V44 / "data" / "REPORTS_V44"
REPORT.mkdir(parents=True, exist_ok=True)
DEST = V44 / "assets" / "equipment"
DEST.mkdir(parents=True, exist_ok=True)

EXTS = {".webp", ".png", ".jpg", ".jpeg", ".gif", ".svg"}
CHAR_HINTS = re.compile(r"(portrait|hero|character|personnage|card-face|reviewed|/cards/)", re.I)

# Known version roots only (no full Downloads walk)
CANDIDATE_ROOTS = []
for pattern in [
    "KI_ARENA_V30_EXTRACT/KI_ARENA_V30",
    "KI_ARENA_V28*/**/KI_ARENA_V28*",
    "KI_ARENA_V27*",
    "KI_ARENA_V26*",
    "KI_ARENA_V25*",
    "KI_ARENA_V24*",
    "KI_ARENA_V23*",
    "KI_ARENA_V22*",
    "KI_ARENA_V21*",
    "KI_ARENA_V20*",
    "KI_ARENA_V19*",
    "KI_ARENA_V18*",
]:
    for p in DL.glob(pattern):
        if p.is_dir():
            CANDIDATE_ROOTS.append(p)

# Deduplicate resolved paths
roots = []
seen = set()
for r in CANDIDATE_ROOTS:
    key = str(r.resolve()).lower()
    if key in seen:
        continue
    seen.add(key)
    roots.append(r)

print("roots", len(roots))
for r in roots[:12]:
    print(" ", r)

EQUIP_SUBS = [
    "assets/equipment",
    "assets/items",
    "assets/relics",
    "assets/gear",
    "assets/weapons",
    "assets/scraped/equipment",
    "assets/wiki/equipment",
]

existing = {p.relative_to(DEST).as_posix().lower(): p for p in DEST.rglob("*") if p.is_file()}
print("dest before", len(existing))

copied = []
by_name: dict[str, list[Path]] = {}

for root in roots:
    for sub in EQUIP_SUBS:
        d = root / sub
        if not d.is_dir():
            continue
        for f in d.rglob("*"):
            if not f.is_file() or f.suffix.lower() not in EXTS:
                continue
            if CHAR_HINTS.search(str(f).replace("\\", "/")):
                continue
            by_name.setdefault(f.name.lower(), []).append(f)
            try:
                rel = f.relative_to(d).as_posix()
            except ValueError:
                rel = f.name
            key = rel.lower()
            target = DEST / rel
            if key in existing and existing[key].stat().st_size >= f.stat().st_size:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, target)
            existing[key] = target
            copied.append({"from": str(f), "to": str(target)})

print("copied", len(copied))

# Referenced paths in V44 sources
refs = set()
for base in [V44 / "src", V44 / "data"]:
    if not base.exists():
        continue
    for f in base.rglob("*"):
        if f.suffix.lower() not in {".js", ".json", ".mjs"}:
            continue
        try:
            t = f.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for m in re.finditer(r"assets/equipment/[A-Za-z0-9_./\-]+\.(?:webp|png|jpg|jpeg|gif|svg)", t):
            refs.add(m.group(0).replace("\\", "/"))

missing = [r for r in sorted(refs) if not (V44 / r).exists()]
print("refs", len(refs), "missing", len(missing))

filled = []
for ref in list(missing):
    name = Path(ref).name.lower()
    cands = by_name.get(name) or []
    if not cands:
        continue
    cands = sorted(
        cands,
        key=lambda p: ({".webp": 0, ".png": 1, ".jpg": 2, ".jpeg": 2, ".svg": 9}.get(p.suffix.lower(), 5), -p.stat().st_size),
    )
    src = cands[0]
    dst = V44 / ref
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    filled.append({"ref": ref, "from": str(src)})
    missing.remove(ref)

print("filled", len(filled), "still", len(missing))

# Manifest wiki URLs already in project (no Google)
manifest_urls = []
for mf in list((V44 / "data").rglob("*equip*.json")) + list((V44 / "data").rglob("*wiki*.json")):
    try:
        blob = mf.read_text(encoding="utf-8", errors="replace")
    except Exception:
        continue
    for m in re.finditer(
        r"https?://[^\"'\s]+(?:wikipedia|wikimedia|fandom|wikia)[^\"'\s]+\.(?:png|jpg|jpeg|webp)",
        blob,
        re.I,
    ):
        manifest_urls.append(m.group(0))

fetched = []
for ref in list(missing)[:60]:
    stem = Path(ref).stem.lower().replace("_", " ").replace("-", " ")
    tokens = [t for t in stem.split() if len(t) > 3]
    for url in manifest_urls:
        uq = urllib.parse.unquote(url).lower()
        if tokens and any(tok in uq for tok in tokens):
            try:
                dst = V44 / ref
                dst.parent.mkdir(parents=True, exist_ok=True)
                req = urllib.request.Request(url, headers={"User-Agent": "KI-ARENA-V44-art-sync/1.0"})
                with urllib.request.urlopen(req, timeout=10) as r:
                    dst.write_bytes(r.read())
                fetched.append({"ref": ref, "url": url})
                missing.remove(ref)
                break
            except Exception as e:
                fetched.append({"ref": ref, "url": url, "error": str(e)[:120]})

# Also copy pack visuals from V30 if different
pack_copied = 0
v30 = Path(r"C:\Users\User\Downloads\KI_ARENA_V30_EXTRACT\KI_ARENA_V30")
for src in (v30 / "assets" / "worlds").rglob("pack-*.webp"):
    rel = src.relative_to(v30)
    dst = V44 / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists() or dst.stat().st_size != src.stat().st_size:
        shutil.copy2(src, dst)
        pack_copied += 1

report = {
    "roots": [str(r) for r in roots],
    "copied_from_versions": len(copied),
    "filled_basename": len(filled),
    "fetched_ok": len([x for x in fetched if "error" not in x]),
    "fetched_err": len([x for x in fetched if "error" in x]),
    "still_missing_count": len(missing),
    "still_missing_sample": missing[:40],
    "pack_copied": pack_copied,
    "dest_total": sum(1 for _ in DEST.rglob("*") if _.is_file()),
}
(REPORT / "equip_art_sync.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(report, indent=2, ensure_ascii=False))
