# -*- coding: utf-8 -*-
"""Apply V47 patch then Royal assets kit onto current game root."""
from pathlib import Path
import shutil
import filecmp

GAME = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
P47 = GAME / "_patch_v47_sur_v45"
ROYAL = GAME / "_patch_v47_royal"

SKIP_TOP = {"_patch_v47_sur_v45", "_patch_v47_royal", "_patch_v45_extract", ".venv-art", "node_modules", ".git"}


def copy_tree(src: Path, dst_root: Path, label: str):
    n = 0
    for p in src.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(src)
        # never copy into nested patch dirs accidentally
        if rel.parts and rel.parts[0] in SKIP_TOP:
            continue
        out = dst_root / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, out)
        n += 1
    print(f"{label}: copied {n} files")


def main():
    # 1) V47 patch sur V45
    copy_tree(P47, GAME, "V47")
    # 2) Royal kit (écrase cards/app/engine/index, ajoute v48)
    copy_tree(ROYAL, GAME, "ROYAL")

    # Ensure critical V47 presentation files still present after royal
    for rel in [
        "src/v47/experience.js",
        "src/v47/game.css",
        "src/v47/recovered-art.js",
        "src/v40/art.js",
        "src/v44/cards.css",
        "src/v44/cinema-template.css",
    ]:
        p = GAME / rel
        print(f"keep {rel}: {p.exists()} size={p.stat().st_size if p.exists() else 0}")

    # index must include v47 + royal css
    idx = (GAME / "index.html").read_text(encoding="utf-8")
    need = ["src/v47/game.css", "src/v48/royal.css", "src/v40/app.js"]
    for n in need:
        print(f"index has {n}: {n in idx}")

    app = (GAME / "src/v40/app.js").read_text(encoding="utf-8")
    eng = (GAME / "src/v40/engine.js").read_text(encoding="utf-8")
    print("app cinemaCard", "cinemaCard" in app)
    print("app mapMarkup48", "mapMarkup48" in app)
    print("app experience", "experience.js" in app)
    print("draft band", "percentile>=.12&&h.percentile<=.34" in eng)
    print("heal.25", "amount:.25" in eng)
    print("gearBaseBoosts", "gearBaseBoosts" in eng)
    print("assets v47", (GAME / "assets/v47").exists())
    print("assets v48 frames", (GAME / "assets/v48/frames").exists())
    print("royal.css", (GAME / "src/v48/royal.css").exists())
    print("map.js", (GAME / "src/v48/map.js").exists())


if __name__ == "__main__":
    main()
