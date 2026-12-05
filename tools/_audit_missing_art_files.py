# -*- coding: utf-8 -*-
"""List hero/object art paths that are missing or tiny on disk."""
from pathlib import Path
import json, hashlib, csv
from collections import Counter

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
# portraits map
portraits = {}
for rel in ["src/v40/portraits.js", "src/v44/approved-art.js", "src/v43/object-art.js"]:
    p = V44 / rel
    if not p.exists():
        continue
    t = p.read_text(encoding="utf-8")
    print(rel, "len", len(t))

# Extract PORTRAITS40 and OBJECT_ART via node for accuracy
import subprocess, tempfile, textwrap

script = textwrap.dedent(
    r"""
import { writeFileSync } from 'node:fs';
import { PORTRAITS40 } from './src/v40/portraits.js';
import { OBJECT_ART } from './src/v43/object-art.js';
import * as E from './src/v40/engine.js';
const rows=[];
for (const w of E.WORLDS){
  const c=E.catalog([w]);
  for (const h of c.heroes){
    const rec=PORTRAITS40[h.id]||{path:h.portrait,status:h.artStatus||''};
    rows.push({kind:'hero',id:h.id,universe:h.universe,name:h.name,path:rec.path||h.portrait||'',status:rec.status||''});
  }
  for (const g of c.items){
    rows.push({kind:'item',id:g.id,universe:g.universe,name:g.name,path:OBJECT_ART[g.id]||'',status:'OBJECT_ART'});
  }
}
writeFileSync('reports/art_paths_v45.json', JSON.stringify(rows));
console.log('rows', rows.length);
"""
)
(V44 / "tools/_dump_art_paths.mjs").write_text(script, encoding="utf-8")
r = subprocess.run(["node", "tools/_dump_art_paths.mjs"], cwd=V44, capture_output=True, text=True)
print(r.stdout, r.stderr[:500] if r.stderr else "")
rows = json.loads((V44 / "reports/art_paths_v45.json").read_text(encoding="utf-8"))

missing, tiny, ok = [], [], []
hashes = {}
for row in rows:
    path = row["path"]
    if not path:
        missing.append(row)
        continue
    fp = V44 / path.replace("\\", "/")
    if not fp.exists():
        missing.append({**row, "reason": "file_missing"})
        continue
    size = fp.stat().st_size
    if size < 800:
        tiny.append({**row, "reason": f"tiny_{size}"})
        continue
    # md5 for shared detection on heroes
    if row["kind"] == "hero":
        h = hashlib.md5(fp.read_bytes()).hexdigest()
        hashes.setdefault(h, []).append(row["id"])
    ok.append(row)

shared = {h: ids for h, ids in hashes.items() if len(ids) > 3}
print("total", len(rows))
print("ok", len(ok), "missing", len(missing), "tiny", len(tiny), "shared_hash_groups>3", len(shared))
print("missing sample", missing[:8])
print("tiny sample", tiny[:8])

out = V44 / "reports/missing_or_bad_art_v45.csv"
with out.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["kind", "id", "universe", "name", "path", "status", "reason"], delimiter=";")
    w.writeheader()
    for r in missing + tiny:
        w.writerow({k: r.get(k, "") for k in w.fieldnames})
print("wrote", out)

# dump shared groups count
shared_ids = [id for ids in shared.values() for id in ids]
print("heroes in large shared groups", len(shared_ids))
(V44 / "reports/shared_art_groups_v45.json").write_text(
    json.dumps({"groups": len(shared), "hero_ids": shared_ids[:500], "sample": {k: v[:8] for k, v in list(shared.items())[:5]}}, indent=2),
    encoding="utf-8",
)
