# -*- coding: utf-8 -*-
from pathlib import Path
import re, json

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
cat = (G / "src/v25/catalog.js").read_text(encoding="utf-8")
m = re.findall(r'portrait:\s*"([^"]+)"', cat)
if not m:
    m = re.findall(r"portrait:\s*'([^']+)'", cat)
print("registry portrait fields", len(m))
print("sample", m[:8])
print("exist", sum(1 for p in m if (G / p).exists()), "/", len(m))

v25 = G / "assets/v25"
if v25.exists():
    for sub in sorted(v25.iterdir())[:20]:
        if sub.is_dir():
            print("v25", sub.name, sum(1 for f in sub.rglob("*") if f.is_file()))

for name in ["_scrap_results.json", "_rescrape_results.json", "scrape_shared_portraits_v45.csv"]:
    for p in G.rglob(name):
        print("REPORT", p.relative_to(G), p.stat().st_size)
        if p.suffix == ".csv":
            lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
            print("csv lines", len(lines))
            print("\n".join(lines[:5]))
        else:
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    print("keys", list(data)[:8], "n", len(data))
                    # sample values
                    for k in list(data)[:2]:
                        print(" ", k, str(data[k])[:160])
                else:
                    print("list", len(data), str(data[:2])[:200])
            except Exception as e:
                print("err", e)

# Compare PORTRAITS40 path vs possible v25 path for same id
por = (G / "src/v40/portraits.js").read_text(encoding="utf-8")
p40 = dict(re.findall(r'"([^"]+)":\{"path":"([^"]+)"', por))
print("p40", len(p40))

# v44 original arts - object only?
v44 = list((G / "assets/v44").rglob("*.webp"))
print("v44 webp", len(v44))

# Mystery CSS v28 block for reuse
css = (G / "src/v44/cards.css").read_text(encoding="utf-8")
i = css.find("/* Mystery V28 validated */")
print("v28 block exists", i >= 0)
