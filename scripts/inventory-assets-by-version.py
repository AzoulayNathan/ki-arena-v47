#!/usr/bin/env python3
"""Inventaire assets + fichiers système cartes par version (V25→V44)."""
from __future__ import annotations
from pathlib import Path
from collections import defaultdict
import hashlib, json, re

ROOTS = {
    "V25": Path(r"C:\Users\User\Downloads\KI_ARENA_V25_AUDIT\KI_ARENA_V25_LOCAL"),
    "V28": Path(r"C:\Users\User\Downloads\KI_ARENA_V28_EXTRACT\KI_ARENA_V28"),
    "V30": Path(r"C:\Users\User\Downloads\KI_ARENA_V30_EXTRACT\KI_ARENA_V30"),
    "V31": Path(r"C:\Users\User\Downloads\KI_ARENA_V31_EXTRACT\KI_ARENA_V31"),
    "V32": Path(r"C:\Users\User\Downloads\KI_ARENA_V32_EXTRACT\KI_ARENA_V32_OPERATIONNEL"),
    "V36": Path(r"C:\Users\User\Downloads\KI_ARENA_V36_EXTRACT\KI_ARENA_V36"),
    "V38": Path(r"C:\Users\User\Downloads\KI_ARENA_V38_EXTRACT\KI_ARENA_V38_RECONSTRUCTION"),
    "V39": Path(r"C:\Users\User\Downloads\KI_ARENA_V39_EXTRACT\KI_ARENA_V39"),
    "V40": Path(r"C:\Users\User\Downloads\KI_ARENA_V40_EXTRACT\KI_ARENA_V40"),
    "V42": Path(r"C:\Users\User\Downloads\KI_ARENA_V42_EXTRACT\KI_ARENA_V40"),
    "V44": Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44"),
}

ASSET_EXTS = {".webp", ".png", ".jpg", ".jpeg", ".svg", ".gif", ".mp3", ".wav", ".woff2", ".webm"}
KEY_PATHS = [
    "src/v19/polish.js",
    "src/v19/card-spec.js",
    "src/v21/cards.js",
    "src/v21/finish.js",
    "src/v21/arcade.css",
    "src/v22/refonte.css",
    "src/v24/polish.css",
    "src/v40/app.js",
    "src/v40/game.css",
    "src/v44/cards.css",
    "src/v43/object-art.js",
    "src/v44/object-art.js",
]

OUT_DIR = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\data\REPORTS_V44")


def face_design(root: Path):
    p = root / "src/v19/polish.js"
    if not p.exists():
        return None
    m = re.search(r"FACE_DESIGN='([^']+)'", p.read_text(encoding="utf-8", errors="ignore"))
    return m.group(1) if m else None


def sha12(p: Path):
    try:
        return hashlib.sha256(p.read_bytes()).hexdigest()[:12]
    except Exception:
        return None


def count_assets(root: Path):
    assets = root / "assets"
    if not assets.exists():
        return {"total": 0, "by_ext": {}, "by_top": {}}
    by_ext = defaultdict(int)
    by_top = defaultdict(int)
    total = 0
    for f in assets.rglob("*"):
        if not f.is_file():
            continue
        ext = f.suffix.lower()
        if ext not in ASSET_EXTS:
            continue
        total += 1
        by_ext[ext] += 1
        try:
            top = f.relative_to(assets).parts[0]
        except Exception:
            top = "."
        by_top[top] += 1
    return {
        "total": total,
        "by_ext": dict(sorted(by_ext.items())),
        "by_top": dict(sorted(by_top.items(), key=lambda x: -x[1])),
    }


def glob_count(root: Path, pattern: str) -> int:
    assets = root / "assets"
    if not assets.exists():
        return 0
    return sum(1 for p in assets.glob(pattern) if p.is_file() and p.suffix.lower() in ASSET_EXTS)


def main():
    out = {}
    for ver, root in ROOTS.items():
        if not root.exists():
            out[ver] = {"exists": False}
            continue
        keys = {}
        for rel in KEY_PATHS:
            p = root / rel
            if p.exists():
                keys[rel] = {"bytes": p.stat().st_size, "sha256_12": sha12(p)}
        out[ver] = {
            "exists": True,
            "root": str(root),
            "FACE_DESIGN": face_design(root),
            "card_system_files": keys,
            "assets": count_assets(root),
            "portraits_count": glob_count(root, "**/portraits/**/*"),
            "worlds_count": glob_count(root, "**/worlds/*"),
            "modes_count": glob_count(root, "**/modes/*"),
        }

    # ULTIMATE pack (not in-game)
    for cand in [
        Path(r"c:\Users\User\Downloads\KI_ARENA_ULTIMATE_CARD_CREATOR\KI_ARENA_ULTIMATE_CARD_CREATOR"),
        Path(r"c:\Users\User\Downloads\KI_ARENA_ULTIMATE_CARD_CREATOR"),
    ]:
        tdir = cand / "templates"
        if tdir.exists():
            out["ULTIMATE_CARD_CREATOR"] = {
                "note": "Pack séparé — PAS la face in-game",
                "root": str(cand),
                "templates": sorted(p.name for p in tdir.glob("*.html")),
            }
            break

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    json_path = OUT_DIR / "ASSETS_PAR_VERSION.json"
    md_path = OUT_DIR / "ASSETS_PAR_VERSION.md"
    json_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# KI ARENA — Assets & faces par version (V25→V44)",
        "",
        "Inventaire local. Face in-game = lineage **tmpl33 / cardMarkup21**.",
        "Les HTML ULTIMATE = pack créateur séparé.",
        "",
    ]
    for ver, info in out.items():
        lines.append(f"## {ver}")
        if ver.startswith("V") and not info.get("exists", True):
            lines.append("- Absent sur disque")
            lines.append("")
            continue
        if ver == "ULTIMATE_CARD_CREATOR":
            lines.append(f"- Note: {info['note']}")
            lines.append(f"- Root: `{info['root']}`")
            lines.append("- Templates: " + ", ".join(f"`{t}`" for t in info["templates"]))
            lines.append("")
            continue
        lines.append(f"- Root: `{info['root']}`")
        lines.append(f"- FACE_DESIGN: `{info.get('FACE_DESIGN')}`")
        a = info.get("assets", {})
        lines.append(f"- Assets media: **{a.get('total', 0)}** fichiers")
        if a.get("by_top"):
            top = ", ".join(f"{k}={v}" for k, v in list(a["by_top"].items())[:12])
            lines.append(f"- Top dossiers assets/: {top}")
        if a.get("by_ext"):
            ext = ", ".join(f"{k}={v}" for k, v in a["by_ext"].items())
            lines.append(f"- Extensions: {ext}")
        lines.append(
            f"- Portraits≈{info.get('portraits_count')} · Mondes≈{info.get('worlds_count')} · Modes≈{info.get('modes_count')}"
        )
        if info.get("card_system_files"):
            lines.append("- Fichiers système cartes:")
            for rel, meta in info["card_system_files"].items():
                lines.append(f"  - `{rel}` · {meta['bytes']} o · sha {meta['sha256_12']}")
        lines.append("")

    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(json_path)
    print(md_path)


if __name__ == "__main__":
    main()
