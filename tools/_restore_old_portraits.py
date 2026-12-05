# -*- coding: utf-8 -*-
"""Restore older portrait/object images into current tree when old copy exists."""
from pathlib import Path
import hashlib
import shutil

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OLD = Path(r"C:\Users\User\Downloads\KI_ARENA_V40_EXTRACT\KI_ARENA_V40")

# Prefer restoring portrait folders that exist in both trees
folders = [
    "assets/v27/portraits",
    "assets/v28/portraits",
    "assets/v36",
    "assets/v40/portraits",
    "assets/portraits",
    "assets/v25/portraits",
]

restored = 0
skipped = 0
for folder in folders:
    src_root = OLD / folder
    if not src_root.exists():
        continue
    for src in src_root.rglob("*"):
        if not src.is_file():
            continue
        if src.suffix.lower() not in {".webp", ".png", ".jpg", ".jpeg"}:
            continue
        rel = src.relative_to(OLD)
        dst = G / rel
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            restored += 1
            continue
        # If sizes differ a lot, prefer older (user asked to restore old visuals)
        if abs(dst.stat().st_size - src.stat().st_size) > 2000:
            # Only overwrite if md5 differs
            if hashlib.md5(dst.read_bytes()).digest() != hashlib.md5(src.read_bytes()).digest():
                shutil.copy2(src, dst)
                restored += 1
            else:
                skipped += 1
        else:
            skipped += 1

print(f"restored={restored} skipped={skipped}")

# Also copy any assets/v44 that might be wrong - leave those
# Verify preview-fx handler
app = (G / "src/v40/app.js").read_text(encoding="utf-8")
i = app.find("preview-fx")
print(app[i : i + 450])
