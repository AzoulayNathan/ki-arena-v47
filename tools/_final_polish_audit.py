# -*- coding: utf-8 -*-
from pathlib import Path
import json, re, subprocess, hashlib

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
OUT = V44 / "data/REPORTS_V44"
app_p = V44 / "src/v40/app.js"
css_p = V44 / "src/v44/cards.css"
app = app_p.read_text(encoding="utf-8")
css = css_p.read_text(encoding="utf-8")

# Ensure pack preview uses open art in aside (already) + CSS
if "pack-choice.selected img" not in css:
    css += "\n.pack-choice.selected img{transform:translateY(-6px) scale(1.04);filter:drop-shadow(0 0 18px #e9b957bb)}\n"
    css_p.write_text(css, encoding="utf-8")

# Uniformize face art more: dark/blurry squares -> cover + position
if "/* uniform card art v2 */" not in css:
    css += """
/* uniform card art v2 */
.v21-face .v21-card-art,
.v21-face .v21-card-art img,
.v44-card-shell img,
.v21-equip-photo{
  object-fit:cover!important;
  object-position:50% 18%!important;
  background:#0b1424;
}
.v21-face .v21-card-art.missing{
  background:linear-gradient(160deg,#1a2740,#0a1220);
}
.v21-icon-face .v21-card-art img{
  object-fit:contain!important;
  object-position:center!important;
  padding:12%;
}
.draft-offers .v21-face,
.pack-result .v21-face,
.pick-reveal .v21-face{
  width:100%;
}
.mode-focus .dual-cta{width:100%;justify-content:center}
"""
    css_p.write_text(css, encoding="utf-8")
    print("css uniform v2")

# Full audit rewrite
app = app_p.read_text(encoding="utf-8")
eng = (V44 / "src/v40/engine.js").read_text(encoding="utf-8")
oa = (V44 / "src/v43/object-art.js").read_text(encoding="utf-8")
media = (V44 / "src/v19/media.js").read_text(encoding="utf-8")
css_all = "\n".join(
    p.read_text(encoding="utf-8")
    for p in [V44 / "src/v40/game.css", V44 / "src/v44/cards.css", V44 / "src/v44/v30-face-bundle.css"]
    if p.exists()
)

audit = {"ok": [], "warn": [], "fail": [], "notes": {}}

def ok(m): audit["ok"].append(m)
def warn(m): audit["warn"].append(m)
def fail(m): audit["fail"].append(m)

for label, path in [("app","src/v40/app.js"),("engine","src/v40/engine.js"),("media","src/v19/media.js"),("cards21","src/v21/cards.js")]:
    r = subprocess.run(["node","--check",str(V44/path)], capture_output=True, text=True)
    (ok if r.returncode==0 else fail)(f"syntax {label}")

(ok if "dual-cta" in app and "play-alt" in css_all else fail)("CTAs Jouer/Reprendre meme style couleurs diff")
setup = app[app.find("function setup"):app.find("function setup")+900]
(ok if "difficulty" not in setup else fail)("setup sans difficulte")
(ok if "sticky-cta" in app and "sticky-cta" in css_all else fail)("monde Jouer sticky devant")
nr = app[app.find("a==='new-run'"):app.find("a==='new-run'")+220]
(ok if "createRun" in nr and "retire" not in nr else fail)("Jouer/new-run sans blocage ni force-fin")
relic = eng[eng.find("if(kind==='relic')"):eng.find("if(kind==='relic')")+300]
(ok if "type:'coins'" not in relic and "heal" in relic else fail)("fin combat choix heal|relique")
(ok if "coins+=" in eng[eng.find("rewardStage===2")-5:eng.find("rewardStage===2")+90] else fail)("or gagne par defaut stage relique")
packs = list((V44/"assets/worlds").glob("*/pack-*.webp"))
uh = {hashlib.md5(p.read_bytes()).hexdigest() for p in packs}
(ok if len(uh)>=12 else fail)(f"diversite packs {len(uh)}/{len(packs)}")
(ok if "v28-mystery" in app and "mystery-spin" in css_all else fail)("choix mystere design V28")
(ok if "reveal-card-wrap" in app else fail)("carte recrutee draft centree")
(ok if "Designs" in app and "atelier" in app else fail)("collection Designs vraie gallery")
(ok if "cardMarkup21" in app else fail)("faces cartes V21/V28")
(ok if "OBJECT_ART" in media else fail)("equip art OBJECT_ART")
paths = re.findall(r'"path"\s*:\s*"([^"]+)"', oa)
exist = sum(1 for p in paths if (V44/p).exists() and (V44/p).stat().st_size>1500)
(ok if exist==len(paths) and exist>1000 else warn)(f"art objets originaux {exist}/{len(paths)}")
(ok if css_all.count("@keyframes")>=8 else warn)(f"animations {css_all.count('@keyframes')} keyframes")
(ok if "AudioContext" in app or "tone(" in media else warn)("SFX presents")
(ok if "pack-open" in app[app.find("function packs"):app.find("function packs")+1600] else warn)("preview crates open")
(ok if "ORIGINAL_DESIGNED" in oa else warn)("crates/equip: designs originaux V44 en place (pas besoin scrap manquant)")

audit["notes"] = {
    "object_art_ok": f"{exist}/{len(paths)}",
    "packs_unique": f"{len(uh)}/{len(packs)}",
    "relic": relic[:200],
}

(OUT/"FULL_AUDIT_V44.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")
md = ["# KI ARENA V44 — Full audit", "", f"OK {len(audit['ok'])} · WARN {len(audit['warn'])} · FAIL {len(audit['fail'])}", "", "## OK"]
md += [f"- {x}" for x in audit["ok"]]
md += ["", "## WARN"] + ([f"- {x}" for x in audit["warn"]] or ["- (none)"])
md += ["", "## FAIL"] + ([f"- {x}" for x in audit["fail"]] or ["- (none)"])
md += ["", "## Notes", f"- object_art: {audit['notes']['object_art_ok']}", f"- packs: {audit['notes']['packs_unique']}"]
(OUT/"FULL_AUDIT_V44.md").write_text("\n".join(md), encoding="utf-8")
print("OK", len(audit["ok"]), "WARN", len(audit["warn"]), "FAIL", len(audit["fail"]))
for x in audit["ok"]:
    print(" OK", x.encode("ascii","replace").decode())
for x in audit["warn"]:
    print(" WARN", x.encode("ascii","replace").decode())
for x in audit["fail"]:
    print(" FAIL", x.encode("ascii","replace").decode())
