# -*- coding: utf-8 -*-
"""Fill missing portrait/equipment files from older local builds (no Google)."""
from __future__ import annotations
import json
import re
import shutil
from pathlib import Path

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
DL = Path(r"C:\Users\User\Downloads")
REPORT = V44 / "data/REPORTS_V44"
EXTS = {".webp", ".png", ".jpg", ".jpeg", ".gif"}

# Only fill non-character? User asked missing images - fill portraits + equip from local versions.
# Prefer exact relative path match under assets/

roots = []
for pat in [
    "KI_ARENA_V28_EXTRACT/KI_ARENA_V28",
    "KI_ARENA_V30_EXTRACT/KI_ARENA_V30",
    "KI_ARENA_V25*",
    "KI_ARENA_V23*",
    "KI_ARENA_V21*",
    "KI_ARENA_V19*",
]:
    for p in DL.glob(pat):
        if p.is_dir():
            roots.append(p)

print("roots", len(roots))

# Build map: relative assets/... -> path, and basename -> paths
by_rel = {}
by_name = {}
for root in roots:
    assets = root / "assets"
    if not assets.is_dir():
        continue
    for f in assets.rglob("*"):
        if not f.is_file() or f.suffix.lower() not in EXTS:
            continue
        try:
            rel = f.relative_to(root).as_posix()
        except ValueError:
            continue
        by_rel.setdefault(rel.lower(), f)
        by_name.setdefault(f.name.lower(), []).append(f)

# Missing referenced portraits/equipment from app media patterns in catalog JSON if any
missing = []
# Scan common portrait dirs expected
for sub in ["portraits-db", "portraits-hxh", "portraits-naruto", "portraits-onepiece", "portraits-jojo", "portraits-berserk", "equipment"]:
    # From refs in previous report sample - read AUDIT still_sample style by scanning V44 catalog
    pass

# Use previous missing list approach: all assets/portraits* and equipment refs in src+data
refs = set()
for base in [V44 / "src", V44 / "data"]:
    for f in base.rglob("*"):
        if f.suffix.lower() not in {".js", ".json", ".mjs"}:
            continue
        try:
            t = f.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for m in re.finditer(
            r"assets/(?:portraits[^\"'\s]*|equipment)/[A-Za-z0-9_./\-]+\.(?:webp|png|jpg|jpeg|gif)",
            t,
        ):
            refs.add(m.group(0).replace("\\", "/"))

missing = [r for r in sorted(refs) if not (V44 / r).exists()]
print("missing", len(missing), "of", len(refs))

filled_rel = []
filled_name = []
still = []
for ref in missing:
    key = ref.lower()
    src = by_rel.get(key)
    if src:
        dst = V44 / ref
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        filled_rel.append(ref)
        continue
    name = Path(ref).name.lower()
    cands = by_name.get(name) or []
    if cands:
        # prefer same parent folder name hint
        hint = Path(ref).parts[1] if len(Path(ref).parts) > 1 else ""
        cands = sorted(
            cands,
            key=lambda p: (
                0 if hint and hint in str(p).replace("\\", "/").lower() else 1,
                {".webp": 0, ".png": 1}.get(p.suffix.lower(), 5),
                -p.stat().st_size,
            ),
        )
        src = cands[0]
        dst = V44 / ref
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        filled_name.append({"ref": ref, "from": str(src)})
        continue
    still.append(ref)

report = {
    "missing_initial": len(missing),
    "filled_exact_rel": len(filled_rel),
    "filled_basename": len(filled_name),
    "still_missing": len(still),
    "still_sample": still[:30],
}
(REPORT / "portrait_fill.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(report, indent=2))
