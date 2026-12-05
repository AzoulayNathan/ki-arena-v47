# -*- coding: utf-8 -*-
from pathlib import Path
from PIL import Image

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
for name in ["DB_chappil.webp", "DB_hyssop.webp", "DB_oni-guide.webp", "DB_pilaf.webp"]:
    p = G / "assets/v40/portraits" / name
    print(name, "exists", p.exists(), "size", p.stat().st_size if p.exists() else None)
    if p.exists():
        try:
            im = Image.open(p)
            print(" ", im.size, im.format, im.mode)
        except Exception as e:
            print("  ERR", e)

# tiny count only by size (fast)
tiny = [p for p in (G / "assets/v40/portraits").glob("*.webp") if p.stat().st_size < 1500]
print("tiny<1500", len(tiny))
print("tiny sample", [p.name for p in tiny[:15]])

for name in ["chappil", "hyssop"]:
    hits = list((G / "assets/v25/portraits").rglob(f"*{name}*.webp"))
    for p in hits[:3]:
        print("v25", p.relative_to(G), p.stat().st_size)
