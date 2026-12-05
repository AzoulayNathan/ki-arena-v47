from pathlib import Path
import re
v30 = Path(r"C:\Users\User\Downloads\KI_ARENA_V30_EXTRACT\KI_ARENA_V30\src")
keys = [".v21-face", "v24-rarity-layer", "finish-gold", "rarity-legendary", "pack-choice", "draft-bottom"]
for css in sorted(v30.rglob("*.css")):
    t = css.read_text(encoding="utf-8", errors="replace")
    hit = [k for k in keys if k in t]
    if hit:
        print(f"{css.relative_to(v30.parent)} :: {hit} :: size={len(t)}")

# sample rarity colors from arcade/refonte/polish
for rel in ["src/v21/arcade.css", "src/v22/refonte.css", "src/v24/polish.css", "src/v19/polish.css"]:
    p = Path(r"C:\Users\User\Downloads\KI_ARENA_V30_EXTRACT\KI_ARENA_V30") / rel
    if not p.exists():
        continue
    t = p.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r"\.rarity-[a-z_]+[^{]*\{[^}]+\}", t):
        s = m.group(0)
        if len(s) < 200:
            print(rel, s[:180].replace("\n", " "))
