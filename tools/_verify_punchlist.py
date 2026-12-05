# -*- coding: utf-8 -*-
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
app = (G / "src/v40/app.js").read_text(encoding="utf-8")
out = []

i = app.find("SFX_WAV")
out.append("SFX\n" + app[i : i + 1000])
i = app.find("a==='preview-fx'")
out.append("\nHANDLER\n" + app[max(0, i - 250) : i + 550])
i = app.find("function fightUnit")
out.append("\nFIGHT\n" + app[i : i + 600])
i = app.find("addEventListener('click'")
out.append("\nCLICK\n" + app[i : i + 800])
i = app.find("function art(")
out.append("\nART\n" + app[i : i + 350])
i = app.find("el.classList.toggle('fallen'")
# paintBattle ko
i = app.find("ko-stamp")
out.append("\nKO refs count " + str(app.count("ko-stamp")))

oa = (G / "src/v43/object-art.js").read_text(encoding="utf-8")
paths = re.findall(r"path:\s*['\"]([^'\"]+)['\"]", oa)
ok = [p for p in paths if (G / p).exists()]
miss = [p for p in paths if not (G / p).exists()]
out.append(f"\nobject paths total={len(paths)} ok={len(ok)} miss={len(miss)}")
out.append("miss sample: " + repr(miss[:12]))
out.append("ok sample: " + repr(ok[:8]))

# Where do object images live?
for sub in ["assets/v43", "assets/objects", "assets/v36/objects", "assets/gear"]:
    p = G / sub
    if p.exists():
        files = list(p.rglob("*"))
        out.append(f"{sub}: {sum(1 for f in files if f.is_file())} files")

# CSS punchlist present
css = (G / "src/v44/cards.css").read_text(encoding="utf-8")
out.append(f"\nCSS punchlist CTA={('punchlist: CTA' in css)} KO={('koStamp47' in css)} FX={('fx-gallery' in css)}")

(G / "reports/verify_punchlist.txt").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out[:40]))
print("...")
print(out[-8:])
