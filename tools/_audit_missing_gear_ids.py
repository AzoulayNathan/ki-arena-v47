# -*- coding: utf-8 -*-
"""Compare catalog gear IDs vs OBJECT_ART / APPROVED coverage."""
from pathlib import Path
import re
import subprocess
import json

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")

# Extract OBJECT_ART keys
oa = (G / "src/v43/object-art.js").read_text(encoding="utf-8", errors="ignore")
oa_ids = set(re.findall(r'"(?:BERSERK|DB|ONEPIECE|NARUTO|HXH|JOJO):[^"]+"', oa))
print("OBJECT_ART ids", len(oa_ids))

# Get catalog items via node
script = r"""
import {catalog} from './src/v40/engine.js';
const c=catalog(['DB','ONEPIECE','NARUTO','HXH','JOJO','BERSERK']);
const items=c.items||[];
const byCat={};
for(const g of items){byCat[g.category]=(byCat[g.category]||0)+1}
const missing=items.filter(g=>!g.portrait || String(g.portrait).includes('missing'));
console.log(JSON.stringify({total:items.length, byCat, missingPortrait:missing.length, sample:missing.slice(0,15).map(g=>({id:g.id,cat:g.category,portrait:g.portrait||null}))},null,2));
"""
(G / "tools/_tmp_cat_audit.mjs").write_text(script, encoding="utf-8")
r = subprocess.run(["node", "tools/_tmp_cat_audit.mjs"], cwd=str(G), capture_output=True, text=True)
print("STDOUT", r.stdout[:3000])
print("STDERR", r.stderr[:1500])

# Also check how portrait is assigned on items in engine
eng = (G / "src/v40/engine.js").read_text(encoding="utf-8")
for m in re.finditer(r".{0,40}portrait.{0,120}", eng):
    s = m.group(0).replace("\n", " ")
    if "item" in s.lower() or "gear" in s.lower() or "OBJECT" in s or "APPROVED" in s:
        print("eng", s[:200])
