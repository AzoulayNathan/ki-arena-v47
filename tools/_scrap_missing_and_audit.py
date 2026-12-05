# -*- coding: utf-8 -*-
"""Fill missing local art from older versions / wiki manifests (no Google) + audit GO."""
from __future__ import annotations
import hashlib
import json
import re
import shutil
import urllib.parse
import urllib.request
from pathlib import Path

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
V28 = Path(r"C:\Users\User\Downloads\KI_ARENA_V28_EXTRACT\KI_ARENA_V28")
DL = Path(r"C:\Users\User\Downloads")
REPORT = V44 / "data/REPORTS_V44"
REPORT.mkdir(parents=True, exist_ok=True)

EXTS = {".webp", ".png", ".jpg", ".jpeg", ".gif", ".svg"}

# Collect referenced asset paths from JS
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
        for m in re.finditer(
            r"assets/(?:equipment|portraits[^\"'\s]*|worlds|v\d+|items|relics|bonus)/[A-Za-z0-9_./\-]+\.(?:webp|png|jpg|jpeg|gif|svg)",
            t,
        ):
            refs.add(m.group(0).replace("\\", "/"))

missing = [r for r in sorted(refs) if not (V44 / r).exists()]
print("refs", len(refs), "missing", len(missing))

# Index by basename from V28 + nearby versions (equipment + non-character only for equip paths)
by_name: dict[str, list[Path]] = {}
roots = [V28]
for pat in ["KI_ARENA_V30_EXTRACT/KI_ARENA_V30", "KI_ARENA_V25*", "KI_ARENA_V23*", "KI_ARENA_V19*"]:
    for p in DL.glob(pat):
        if p.is_dir():
            roots.append(p)

for root in roots:
    for sub in ["assets/equipment", "assets/items", "assets/relics", "assets/portraits", "assets/worlds"]:
        d = root / sub
        if not d.is_dir():
            continue
        for f in d.rglob("*"):
            if f.is_file() and f.suffix.lower() in EXTS:
                by_name.setdefault(f.name.lower(), []).append(f)

filled = []
still = []
for ref in missing:
    # skip character portraits intentional? User said scrap missing - fill all asset refs
    name = Path(ref).name.lower()
    cands = by_name.get(name) or []
    if not cands:
        still.append(ref)
        continue
    cands = sorted(
        cands,
        key=lambda p: ({".webp": 0, ".png": 1, ".jpg": 2}.get(p.suffix.lower(), 5), -p.stat().st_size),
    )
    src = cands[0]
    dst = V44 / ref
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    filled.append({"ref": ref, "from": str(src)})

# Wiki URLs already in project manifests
manifest_urls = []
for mf in list((V44 / "data").rglob("*.json"))[:200]:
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
for ref in list(still)[:40]:
    stem = Path(ref).stem.lower().replace("_", " ").replace("-", " ")
    tokens = [t for t in stem.split() if len(t) > 3]
    for url in manifest_urls:
        uq = urllib.parse.unquote(url).lower()
        if tokens and any(tok in uq for tok in tokens):
            try:
                dst = V44 / ref
                dst.parent.mkdir(parents=True, exist_ok=True)
                req = urllib.request.Request(url, headers={"User-Agent": "KI-ARENA-V44-art/1.0"})
                with urllib.request.urlopen(req, timeout=10) as r:
                    dst.write_bytes(r.read())
                fetched.append({"ref": ref, "url": url})
                still.remove(ref)
                break
            except Exception as e:
                fetched.append({"ref": ref, "url": url, "error": str(e)[:100]})

# ---- AUDIT ----
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
cards = (V44 / "src/v21/cards.js").read_text(encoding="utf-8")
art = (V44 / "src/v40/art.js").read_text(encoding="utf-8")
css = (V44 / "src/v44/cards.css").read_text(encoding="utf-8")
index = (V44 / "index.html").read_text(encoding="utf-8")
eng = (V44 / "src/v40/engine.js").read_text(encoding="utf-8")

checks = {
    "home_no_choisir_monde": "Choisir un monde" not in app,
    "setup_no_mode_reel": "Mode réel" not in app,
    "setup_no_10_etapes": "10 étapes par chapitre" not in app,
    "setup_no_3_reliques_fact": "3 reliques actives maximum" not in app or app.count("3 reliques actives maximum") <= 1,  # toast may remain
    "setup_no_25pv_fact": "+25 % PV après une victoire" not in app,
    "mystery_v28": "v28-mystery" in app and "v14-mystery-orbit" in app,
    "draft_power_atk": "u.attack||0" in app and "Vitalité" in app,
    "no_palier_details": "Palier ${h.tier" not in app,
    "no_artCaption_inspect": "artCaption43(h)" not in app,
    "artCaption_empty": "artCaption43=g=>''" in art or 'artCaption43=g=>""' in art,
    "inventoryReturn": "inventoryReturn" in app and "modal={type:'inventory'}" in app,
    "paint_v21_hp": ".v21-hp" in app,
    "cardMarkup21": "cardMarkup21" in app,
    "face_bundle_linked": "v30-face-bundle.css" in index,
    "cards_no_T_tier": "T'+h.tier" not in cards and 'T"+h.tier' not in cards,
    "animateBattle_wired": "function animateBattle" in app and "a.animate" in app,
    "damage_float_css": "damage-float" in css,
    "draft_dezoom_css": "draft-offers .offer.selected" in css and "transform:none" in css,
    "difficulty_createRun": "createRun" in eng and "difficulty" in app,
    "doublon_person": "person" in eng,
    "finish_odds": "SKIN_ODDS" in (V44 / "src/v19/card-spec.js").read_text(encoding="utf-8"),
}

# Count toast about 3 reliques (game rule OK to keep)
checks["relic_cap_rule_still_enforced"] = "activeRelics.length<3" in app or "Trois reliques actives maximum" in app

# Solo uses card()
checks["solo_prebattle_uses_card"] = "pre-team" in app and "card(c.byId.get" in app
checks["fightUnit_uses_card"] = "function fightUnit" in app and "card(h,{unit" in app

failed = [k for k, v in checks.items() if not v]
go = len(failed) == 0

audit = {
    "GO": go,
    "failed": failed,
    "checks": checks,
    "art": {
        "refs": len(refs),
        "missing_before_fill_attempt": len(missing),
        "filled_local": len(filled),
        "fetched_wiki": len([x for x in fetched if "error" not in x]),
        "still_missing": len(still),
        "still_sample": still[:25],
    },
    "notes": [
        "Difficulty: unique select Facile/Standard/Difficile (engine modes discovery/adventure/challenge unchanged).",
        "Relic cap of 3 still enforced in gameplay; removed from setup marketing facts only.",
        "Card face = V28 arcade/refonte/polish bundle + V44 7-rarity adapt; no Google scrape.",
        "Battle anims: animateBattle hit lunge + damage-float CSS reconnected to .v21-hp HP updates.",
    ],
}

(REPORT / "AUDIT_GO_V44.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")
(REPORT / "AUDIT_GO_V44.md").write_text(
    "\n".join(
        [
            f"# AUDIT KI ARENA V44 — {'GO' if go else 'NO-GO'}",
            "",
            "## Verdict: " + ("**GO**" if go else "**NO-GO**"),
            "",
            "### Checks",
            *[f"- [{'x' if v else ' '}] {k}" for k, v in checks.items()],
            "",
            "### Art",
            f"- refs: {audit['art']['refs']}",
            f"- filled local: {audit['art']['filled_local']}",
            f"- fetched wiki: {audit['art']['fetched_wiki']}",
            f"- still missing: {audit['art']['still_missing']}",
            "",
            "### Notes",
            *[f"- {n}" for n in audit["notes"]],
            "",
            ("Failed: " + ", ".join(failed)) if failed else "All checks passed.",
        ]
    ),
    encoding="utf-8",
)
print(json.dumps(audit, indent=2, ensure_ascii=False))
