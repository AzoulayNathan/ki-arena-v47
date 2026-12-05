#!/usr/bin/env python3
"""Replace review() in sources-art-v44.py with filtered V44 dashboard."""
from pathlib import Path

p = Path(__file__).resolve().parent / "sources-art-v44.py"
t = p.read_text(encoding="utf-8")
idx = t.find("def review(groups):")
idx2 = t.find("def auto_strong")
if idx < 0 or idx2 < 0:
    raise SystemExit(f"anchors missing {idx} {idx2}")

# Keep review body in a separate .py fragment written as source text.
new_review = Path(__file__).with_name("_review_fn_v44.py.txt").read_text(encoding="utf-8")
if not new_review.startswith("def review"):
    raise SystemExit("bad fragment")
p.write_text(t[:idx] + new_review + ("\n" if not new_review.endswith("\n") else "") + t[idx2:], encoding="utf-8")
print("patched", p, "bytes", p.stat().st_size)
