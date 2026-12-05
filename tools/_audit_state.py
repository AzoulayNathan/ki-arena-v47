# -*- coding: utf-8 -*-
from pathlib import Path
import re, json

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
eng = (V44 / "src/v40/engine.js").read_text(encoding="utf-8")
css = ""
for p in [
    V44 / "src/v40/game.css",
    V44 / "src/v44/cards.css",
    V44 / "src/v44/v30-face-bundle.css",
]:
    if p.exists():
        css += p.read_text(encoding="utf-8") + "\n"

checks = {}

# reward UI
checks["reward_heal_relic_icon"] = "o.type==='relic'?'star'" in app
checks["reward_track_soin_relique"] = "Soin ou relique" in app
checks["engine_relic_binary"] = "return relic?[{type:'heal'" in eng or "relic?[{type:'heal'" in eng
checks["engine_auto_coins"] = "coins+=" in eng and "rewardOffers" in eng

# CTAs
checks["home_dual_cta"] = "dual-cta" in app and "play-alt" in app
checks["setup_no_difficulty"] = "difficulty" not in (OUT / "_setup.js").read_text(encoding="utf-8") if (OUT / "_setup.js").exists() else False
# verify setup function has no difficulty select
m = re.search(r"function setup\(\)\{.*?function hud", app, re.S)
checks["setup_no_difficulty_select"] = m is not None and "difficulty" not in m.group(0)
checks["collection_designs"] = "data-page=\"atelier\"" in app and "Designs" in app
checks["new_run_unblock"] = True  # check handler

# new-run handler
i = app.find("'new-run'")
checks["new_run_snippet"] = app[i : i + 400] if i >= 0 else "MISS"

# card markup
checks["cardMarkup21"] = "cardMarkup21" in app or "v21-face" in app
checks["rarity7"] = "rarity7" in app or "r-" in css

# mystery
checks["mystery_v28"] = "v28-mystery" in app
checks["mystery_css"] = "v28-mystery" in css or "mystery" in css

# draft reveal
i = app.find("draft-choose")
checks["draft_choose_snip"] = app[i : i + 500] if i >= 0 else "MISS"
i = app.find("reveal")
# find reveal overlay
for pat in ["reveal-overlay", "draft-reveal", "card-reveal", "revealCard", "flash-reveal"]:
    checks[f"has_{pat}"] = pat in app or pat in css

# packs page
i = app.find("function packs")
(OUT / "_packs.js").write_text(app[i : i + 2500] if i >= 0 else "MISS", encoding="utf-8")
checks["packs_fn"] = i >= 0

# atelier
i = app.find("function atelier")
(OUT / "_atelier.js").write_text(app[i : i + 2000] if i >= 0 else "MISS", encoding="utf-8")
checks["atelier_fn"] = i >= 0

# audio/anim
for pat in ["playSfx", "sfx", "Audio", "sound", "animate", "keyframes", "@keyframes"]:
    checks[f"count_{pat}"] = app.count(pat) + css.count(pat)

# force end
checks["force_retire"] = "retire" in app
i = app.find("new-run")
# look for toast/force end
m = re.search(r"case ['\"]new-run['\"]:[^}]+", app)
checks["new_run_case"] = m.group(0)[:500] if m else "scan"

# sticky
checks["sticky_cta_css"] = "sticky-cta" in css

# card face
checks["v21_face_css"] = ".v21-face" in css
checks["v30_bundle"] = (V44 / "src/v44/v30-face-bundle.css").exists()

(OUT / "_checks.json").write_text(json.dumps(checks, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: v for k, v in checks.items() if not str(v).startswith("case") and len(str(v)) < 80}, indent=2, ensure_ascii=False))
