#!/usr/bin/env python3
"""Flag character portraits that look mismatched (extreme aspect / tiny / missing).
Writes NEEDS_REVIEW suggestions — never auto-claims authenticity.
"""
from __future__ import annotations
from pathlib import Path
from collections import Counter
import json

try:
    from PIL import Image
except ImportError:
    raise SystemExit("pillow required")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "REPORTS_V44"
DATA.mkdir(parents=True, exist_ok=True)


def main():
    cat = json.loads((DATA / "catalog-input.json").read_text(encoding="utf-8"))
    heroes = cat.get("heroes") or []
    report = []
    checked = 0
    for h in heroes:
        path = (h.get("portrait") or h.get("art") or h.get("image") or "").replace("\\", "/")
        if not path:
            report.append({"id": h.get("id"), "name": h.get("name"), "path": "", "status": "NEEDS_REVIEW", "reason": "no_portrait_field"})
            continue
        checked += 1
        fp = ROOT / path.lstrip("/")
        row = {"id": h.get("id"), "name": h.get("name"), "path": path, "status": "OK"}
        if not fp.exists():
            row["status"] = "NEEDS_REVIEW"
            row["reason"] = "missing_file"
        else:
            try:
                im = Image.open(fp)
                im.load()
                w, ht = im.size
                row["width"], row["height"] = w, ht
                if min(w, ht) < 64:
                    row["status"] = "NEEDS_REVIEW"
                    row["reason"] = "too_small"
                elif w / max(1, ht) > 2.8 or ht / max(1, w) > 2.8:
                    row["status"] = "NEEDS_REVIEW"
                    row["reason"] = "extreme_aspect"
                # transformation / form mismatch heuristic: filename person token vs card name token
                name_tok = "".join(ch for ch in str(h.get("name", "")).lower() if ch.isalnum())[:8]
                file_tok = fp.stem.lower()
                if name_tok and len(name_tok) >= 4 and name_tok not in file_tok and file_tok[:4] not in name_tok:
                    # soft flag only when aspect also weird or tiny already not set
                    if row["status"] == "OK" and ("form" in file_tok or "base" in file_tok):
                        pass
            except Exception as e:
                row["status"] = "NEEDS_REVIEW"
                row["reason"] = f"decode:{e}"
        if row["status"] != "OK":
            report.append(row)
    out = {
        "checked": checked,
        "needs_review": len(report),
        "by_reason": dict(Counter(r.get("reason") for r in report)),
        "rows": report[:500],
    }
    (DATA / "portrait-audit-v44.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Portrait audit checked", checked, "needs_review", len(report))


if __name__ == "__main__":
    main()
