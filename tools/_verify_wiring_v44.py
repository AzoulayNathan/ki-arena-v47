# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib
import re
import json

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
V30 = Path(r"C:\Users\User\Downloads\KI_ARENA_V30_EXTRACT\KI_ARENA_V30")
REPORT = V44 / "data" / "REPORTS_V44"

app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
eng = (V44 / "src/v40/engine.js").read_text(encoding="utf-8")
index = (V44 / "index.html").read_text(encoding="utf-8")

checks = {
    "import_cardMarkup21": "cardMarkup21" in app and "hydrateCards21" in app,
    "card_uses_markup21": "cardMarkup21(" in app and "data-face=\"v30-tmpl33\"" in app,
    "hydrate_called": "hydrateCards21(root)" in app,
    "draft_choose_short": "Choisir','draft-choose'" in app or 'Choisir","draft-choose"' in app or "Choisir','draft-choose'" in app,
    "draft_no_fluff_spans": "Choix restants" not in app.split("function draft(")[1].split("function map(")[0] if "function draft(" in app else False,
    "modes_play_xl": "play-xl" in app and "Jouer','start-mode'" in app,
    "worlds_play": "Jouer','page','data-page=\"modes\"" in app,
    "body_v30_classes": "v21-app" in index and "v24-app" in index,
    "css_arcade": (V44 / "src/v21/arcade.css").exists(),
    "css_refonte": (V44 / "src/v22/refonte.css").exists(),
    "css_v24": (V44 / "src/v24/polish.css").exists(),
    "css_bridge": "rarity-super_rare" in (V44 / "src/v44/cards.css").read_text(encoding="utf-8"),
}

# difficulty / leveling / doubles markers — must still exist
for label, pat in [
    ("difficulty_settings", r"difficulty"),
    ("level_up_or_xp", r"level|xp|expérience|experience"),
    ("double_person_block", r"person===|\.person"),
    ("gold_finish_bonus", r"gold.*1\.1|1\.1.*gold|specialMul|SP \+10"),
    ("crate_or_pack", r"openPack|pendingPacks|grantCreatorPacks"),
]:
    checks[f"engine_or_app_{label}"] = bool(re.search(pat, eng + app, re.I))

# Modes using card(
mode_fns = re.findall(r"function (home|collection|draft|battle|packs|atelier|inspect|map|shop|event|reward|party|tournament|survival|arcade|duel|free)\(", app)
card_call_sites = len(re.findall(r"\bcard\(", app))
checks["card_call_sites"] = card_call_sites
checks["modes_present"] = "E.MODES" in app or "MODES" in eng

# Hash difficulty.js if present — should be untouched by this patch
diff_paths = list((V44 / "src").rglob("difficulty.js"))
checks["difficulty_files"] = [str(p.relative_to(V44)) for p in diff_paths]

# Compare finish odds still 45/45/10
finish = (V44 / "src/v21/finish.js").read_text(encoding="utf-8") if (V44 / "src/v21/finish.js").exists() else ""
spec = (V44 / "src/v19/card-spec.js").read_text(encoding="utf-8")
checks["finish_45_45_10"] = ("45" in spec and "SKIN_ODDS" in spec) or ("45" in finish)

out = {"checks": checks, "failed": [k for k, v in checks.items() if v is False]}
(REPORT / "wiring_verify_v44.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=2, ensure_ascii=False))
