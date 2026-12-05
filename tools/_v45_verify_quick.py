# -*- coding: utf-8 -*-
from pathlib import Path
import re

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
eng = (V44 / "src/v40/engine.js").read_text(encoding="utf-8")
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")

# Event IDs
for p in [V44 / "src/v40/engine.js", V44 / "src/v25/events.js", V44 / "src/v22/events.js"]:
    if not p.exists():
        continue
    t = p.read_text(encoding="utf-8")
    if "spring" in t and ("EVENTS" in t or "events" in t.lower()):
        ids = re.findall(r"id:\s*['\"]([^'\"]+)['\"]", t)
        print(p.name, "sample ids", ids[:15])

m = re.search(r"const EVENT_ART=\{([^}]+)\}", app)
print("EVENT_ART", m.group(1) if m else "MISSING")

# Draft / N criteria markers
checks = {
    "draft percentile band": "h.percentile>=.12&&h.percentile<=.34" in eng,
    "reward percentile hero": "h.percentile<" in eng and "h.percentile>" in eng,
    "encounter centre percentile": "h.percentile-centre" in eng,
    "catalog N": "N:heroes.length" in eng,
    "heal .25": "amount:.25" in eng,
    "withGearStats items": "withGearStats({" in eng,
    "gearBaseBoosts": "export function gearBaseBoosts" in eng,
}
for k, v in checks.items():
    print(("OK" if v else "FAIL"), k)

# percentile from registry
for rel in ["src/v25/catalog.js", "src/v20/catalog.js", "src/arena/catalog.js"]:
    p = V44 / rel
    if p.exists():
        t = p.read_text(encoding="utf-8")
        print(rel, "percentileProfile", "percentileProfile" in t, "NORMALIZATION", "NORMALIZATION" in t)

# cinema overlap selectors that would collide with v21
css = (V44 / "src/v44/cinema-template.css").read_text(encoding="utf-8")
print("cinema scoped to .ka-card", css.count(".ka-card") >= 3)
print("no bare .v21-face HUD override collisions beyond nesting", ".v21-face .name" not in css and ".v21-face .stats" not in css)

# event assets exist
for key in ["event-shrine.webp", "act-forge.webp", "event-ambush.webp", "event-mirror.webp", "act-moons.webp"]:
    print("asset", key, (V44 / "assets/v24/scenes" / key).exists())
