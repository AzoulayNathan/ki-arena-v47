# -*- coding: utf-8 -*-
from pathlib import Path
V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
out = V44 / "data/REPORTS_V44"
eng = (V44 / "src/v40/engine.js").read_text(encoding="utf-8")
app = (V44 / "src/v40/app.js").read_text(encoding="utf-8")

i = eng.find("function rewardOffers")
j = eng.find("\nfunction ", i + 1)
(out / "_rewardOffers.js").write_text(eng[i:j], encoding="utf-8")
i = eng.find("function chooseReward")
j = eng.find("\nfunction ", i + 1)
(out / "_chooseReward.js").write_text(eng[i:j], encoding="utf-8")

for fn in ["home", "setup", "packs", "worlds", "reward", "showReveal", "atelier"]:
    i = app.find(f"function {fn}(")
    j = app.find("\nfunction ", i + 1) if i >= 0 else -1
    (out / f"_fn_{fn}.js").write_text(app[i:j] if i >= 0 else "MISSING", encoding="utf-8")
    print(fn, i, (j - i) if i >= 0 else 0)

# new-run handler
i = app.find("a==='new-run'")
(out / "_new_run.js").write_text(app[i : i + 600], encoding="utf-8")
i = app.find("a==='start-mode'")
(out / "_start_mode.js").write_text(app[i : i + 700], encoding="utf-8")

# cue/sfx
i = app.find("function cue")
(out / "_cue.js").write_text(app[i : i + 800] if i >= 0 else "no cue", encoding="utf-8")

# pack assets elsewhere
from pathlib import Path as P
DL = P(r"C:\Users\User\Downloads")
packish = []
for root in DL.glob("KI_ARENA_V*"):
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        n = p.name.lower()
        if p.suffix.lower() in {".webp", ".png"} and ("pack" in n or "crate" in n or "booster" in n):
            packish.append(str(p))
(out / "_all_pack_files.txt").write_text("\n".join(packish[:200]), encoding="utf-8")
print("packish", len(packish))
