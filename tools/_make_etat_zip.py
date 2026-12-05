# -*- coding: utf-8 -*-
"""Build a playable <300MB zip of the current game state."""
from pathlib import Path
import zipfile
import os

ROOT = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = Path(r"C:\Users\User\Downloads\KI_ARENA_V45_ETAT_JEU_LEGER.zip")

# Directory name segments to skip anywhere in the path
SKIP_DIR_NAMES = {
    ".venv-art",
    "node_modules",
    ".git",
    "_patch_v45_extract",
    "archives",
    "tools",
    "reports",
    "DESIGN_CINEMA",
    "playwright",
    "cache",
    # heavy default / legacy art trees
    "v43",
    "v44",  # assets/v44 original defaults — keep src/v44 code via path check
    "v33",
    "v27",
    "v36",
    "v15",
    "v16",
    "v11",
    "v9",
    "v20",
    "v21",
    "v13",
    "v17",
    "v28",
    "v30",
    "v31",
    "v32",
    "v38",
    "CATALOGUE_V27",
    "CATALOGUE_V28",
    "REPORTS_V40",
    "REPORTS_V31",
    "REPORTS_V32",
    "REPORTS_V36",
    "REPORTS_V37",
    "REPORTS_V38",
    "REPORTS_V30",
    "REPORTS_V45",
}

# Always keep source templates even if folder named v44
KEEP_PREFIXES = (
    "src/",
    "src\\",
)

SKIP_SUFFIXES = (".log", ".tmp", ".bak", ".mangled.bak")
SKIP_FILES = {"GALERIE_CINEMA_04.html"}


def should_skip(rel: Path) -> bool:
    s = rel.as_posix()
    if s in SKIP_FILES or any(s.endswith(x) for x in SKIP_SUFFIXES):
        return True
    parts = rel.parts
    # Keep src/v44 and src/v43 code
    if parts and parts[0] == "src":
        return False
    # Keep assets/equipment, assets/v40, assets/v25, assets/worlds, assets/v24, portraits-jojo, v22 icons, v14
    if parts and parts[0] == "assets":
        if len(parts) >= 2 and parts[1] in SKIP_DIR_NAMES:
            return True
        return False
    for p in parts:
        if p in SKIP_DIR_NAMES:
            return True
    return False


def main():
    if OUT.exists():
        try:
            OUT.unlink()
        except PermissionError:
            alt = OUT.with_name(OUT.stem + "_2.zip")
            print("locked, using", alt)
            out = alt
        else:
            out = OUT
    else:
        out = OUT

    count = 0
    total = 0
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path in ROOT.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(ROOT)
            if should_skip(rel):
                continue
            # nest under KI_ARENA_V45/
            arc = Path("KI_ARENA_V45") / rel
            try:
                zf.write(path, arc.as_posix())
                count += 1
                total += path.stat().st_size
            except Exception as e:
                print("skip", rel, e)
            if count % 2000 == 0:
                print(count, "files…", flush=True)

    mb = out.stat().st_size / (1024 * 1024)
    raw = total / (1024 * 1024)
    print(f"files={count} raw_MB={raw:.1f} zip_MB={mb:.1f}")
    print("OUT", out)
    if mb >= 300:
        raise SystemExit(f"ZIP too large: {mb:.1f} MB")


if __name__ == "__main__":
    main()
