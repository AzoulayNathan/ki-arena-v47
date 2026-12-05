# -*- coding: utf-8 -*-
"""Full coherence audit for KI ARENA V44."""
from pathlib import Path
import json, re, hashlib, subprocess

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
OUT.mkdir(parents=True, exist_ok=True)

app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")
eng = (V44 / "src/v40/engine.js").read_text(encoding="utf-8")
css = "\n".join(
    p.read_text(encoding="utf-8")
    for p in [
        V44 / "src/v40/game.css",
        V44 / "src/v44/cards.css",
        V44 / "src/v44/v30-face-bundle.css",
    ]
    if p.exists()
)
media = (V44 / "src/v19/media.js").read_text(encoding="utf-8")
cards = (V44 / "src/v21/cards.js").read_text(encoding="utf-8")

audit = {"ok": [], "warn": [], "fail": [], "notes": {}}

def ok(msg): audit["ok"].append(msg)
def warn(msg): audit["warn"].append(msg)
def fail(msg): audit["fail"].append(msg)

# syntax
for label, path in [("app", "src/v40/app.js"), ("engine", "src/v40/engine.js"), ("media", "src/v19/media.js"), ("cards21", "src/v21/cards.js")]:
    r = subprocess.run(["node", "--check", str(V44 / path)], capture_output=True, text=True)
    (ok if r.returncode == 0 else fail)(f"syntax {label}")

# CTAs
(ok if "dual-cta" in app and "play-alt" in app else fail)("home/setup dual Jouer/Reprendre style")
(ok if "play-alt" in css and "dual-cta" in css else fail)("CSS play-alt / dual-cta")
(ok if re.search(r"function setup\(\)\{[^}]*Nouvelle aventure", app) or "Nouvelle aventure" in app[app.find("function setup"):app.find("function setup")+800] else fail)("setup Nouvelle aventure")
setup_chunk = app[app.find("function setup"): app.find("function setup") + 900]
(ok if "difficulty" not in setup_chunk else fail)("setup sans choix difficulté")
(ok if "sticky-cta" in css and "sticky-cta" in app else warn)("monde Jouer sticky sans scroll")

# new-run unblock
nr = app[app.find("a==='new-run'"): app.find("a==='new-run'") + 200]
(ok if "createRun" in nr and "toast" not in nr else fail)("new-run ne bloque pas")

# rewards heal|relic
relic_line = eng[eng.find("if(kind==='relic')"): eng.find("if(kind==='relic')") + 320]
(ok if "type:'coins'" not in relic_line and "type:'heal'" in relic_line else fail)("relic stage = heal|relique seulement")
(ok if "rewardStage===2" in eng and "coins+=" in eng[eng.find("rewardStage===2") - 5 : eng.find("rewardStage===2") + 80] else warn)("or auto au stage relique")
(ok if "Soin ou relique" in app else fail)("UI track Soin ou relique")

# packs diversity
packs = list((V44 / "assets/worlds").glob("*/pack-*.webp"))
hashes = {hashlib.md5(p.read_bytes()).hexdigest() for p in packs}
(ok if len(packs) >= 12 and len(hashes) >= 12 else fail)(f"packs uniques {len(hashes)}/{len(packs)}")

# mystery
(ok if "v28-mystery" in app and "v14-mystery-orbit" in app else fail)("mystery markup V28")
(ok if "mystery-spin" in css or "v28-mystery" in css else fail)("mystery CSS")

# reveal center
(ok if "reveal-card-wrap" in app and "pick-reveal" in css else fail)("draft reveal centré")

# collection designs
(ok if "Designs" in app and "atelier" in app and "design-gallery" in app else fail)("collection → Designs gallery")

# card face
(ok if "cardMarkup21" in app and "v21-face" in cards else fail)("faces V21/V28")
(ok if "rarity7" in cards or "rarity7-" in cards else fail)("7 raretés")

# equipment art wire
(ok if "OBJECT_ART" in media and "equipmentArtUrl" in media else fail)("equipmentArtUrl → OBJECT_ART")

# scrap
scrap = json.loads((OUT / "_scrap_results.json").read_text(encoding="utf-8")) if (OUT / "_scrap_results.json").exists() else []
ok_n = sum(1 for x in scrap if x.get("ok"))
audit["notes"]["scrap_ok"] = ok_n
audit["notes"]["scrap_total"] = len(scrap)
(ok if ok_n >= 50 else warn)(f"scrap images équipement {ok_n}/{len(scrap)}")

# OBJECT_ART path existence sample
oa = (V44 / "src/v43/object-art.js").read_text(encoding="utf-8")
paths = re.findall(r"path\s*:\s*['\"]([^'\"]+)['\"]", oa)
exist = 0
missing_paths = []
for p in paths[:400]:
    fp = V44 / p
    if fp.exists() and fp.stat().st_size > 1500:
        exist += 1
    else:
        missing_paths.append(p)
audit["notes"]["object_art_paths_checked"] = min(400, len(paths))
audit["notes"]["object_art_paths_ok"] = exist
audit["notes"]["object_art_total_entries"] = len(paths)
(ok if exist > 50 else warn)(f"OBJECT_ART fichiers présents {exist}/{min(400,len(paths))}")

# anims / sfx
(ok if "@keyframes" in css and css.count("@keyframes") >= 5 else warn)(f"animations CSS keyframes={css.count('@keyframes')}")
(ok if "audioContext" in app or "AudioContext" in app or "tone(" in media else warn)("SFX AudioContext/tone")
(ok if "cue(" in app or "tone(" in media else warn)("hooks sonores")

# force end
(ok if "retire" in app else warn)("quit volontaire présent (retire)")
# ensure new-run doesn't call retire
(ok if "retire" not in nr else fail)("new-run ne force pas retire")

# pack preview open
(ok if "pack-open.webp" in app[app.find("function packs"): app.find("function packs") + 1500] else warn)("preview pack ouvert")

audit["notes"]["relic_line"] = relic_line[:280]
audit["notes"]["new_run"] = nr[:180]

(OUT / "FULL_AUDIT_V44.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")

# Markdown report
lines = ["# KI ARENA V44 — Full audit", "", f"- OK: **{len(audit['ok'])}**", f"- WARN: **{len(audit['warn'])}**", f"- FAIL: **{len(audit['fail'])}**", ""]
lines.append("## OK")
lines += [f"- {x}" for x in audit["ok"]]
lines.append("\n## WARN")
lines += [f"- {x}" for x in audit["warn"]] or ["- (aucun)"]
lines.append("\n## FAIL")
lines += [f"- {x}" for x in audit["fail"]] or ["- (aucun)"]
lines.append("\n## Notes")
for k, v in audit["notes"].items():
    if k in ("relic_line", "new_run"):
        continue
    lines.append(f"- {k}: `{v}`")
(OUT / "FULL_AUDIT_V44.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
