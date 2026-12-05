# -*- coding: utf-8 -*-
"""Copy bonus/relic/consommable art folders from older versions (non-character)."""
from __future__ import annotations
import json
import shutil
from pathlib import Path

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
DL = Path(r"C:\Users\User\Downloads")
REPORT = V44 / "data" / "REPORTS_V44"

SUBS = [
    "assets/bonus",
    "assets/consommables",
    "assets/relics",
    "assets/reliques",
    "assets/items",
    "assets/gear",
    "assets/weapons",
    "assets/armes",
]

roots = []
for pat in [
    "KI_ARENA_V30_EXTRACT/KI_ARENA_V30",
    "KI_ARENA_V28_EXTRACT/KI_ARENA_V28",
    "KI_ARENA_V25*",
    "KI_ARENA_V23*",
    "KI_ARENA_V21*",
    "KI_ARENA_V19*",
]:
    for p in DL.glob(pat):
        if p.is_dir():
            roots.append(p)

copied = []
for root in roots:
    for sub in SUBS:
        src_dir = root / sub
        if not src_dir.is_dir():
            continue
        dst_dir = V44 / sub
        for f in src_dir.rglob("*"):
            if not f.is_file():
                continue
            if any(h in str(f).lower() for h in ("portrait", "character", "hero", "reviewed")):
                continue
            rel = f.relative_to(src_dir)
            dst = dst_dir / rel
            if dst.exists() and dst.stat().st_size >= f.stat().st_size:
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
            copied.append(str(dst.relative_to(V44)))

report = {"copied": len(copied), "sample": copied[:30]}
(REPORT / "bonus_relic_sync.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
