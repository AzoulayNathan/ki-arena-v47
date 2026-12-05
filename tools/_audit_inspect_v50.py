# -*- coding: utf-8 -*-
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
P = Path(r"C:\Users\User\Downloads\KI_ARENA_V50_PATCH_COMBAT_AUDIO_EXTRACT")

print("=== CURRENT INDEX ===")
print((G / "index.html").read_text(encoding="utf-8"))

print("\n=== PATCH APP mystery ===")
papp = (P / "src/v40/app.js").read_text(encoding="utf-8")
m = re.search(r"if\(hidden\)return `[\s\S]*?`;(?=const skin=)", papp)
print(m.group(0)[:800] if m else "NONE")
print("v50 imports/refs:", papp.count("v50"), "playProfile", papp.count("playProfile"), "AudioV50", papp.count("Audio"), "from './", [x for x in re.findall(r"from ['\"][^'\"]+['\"]", papp)[:20]])

print("\n=== CURRENT APP mystery ===")
capp = (G / "src/v40/app.js").read_text(encoding="utf-8")
m = re.search(r"if\(hidden\)return `[\s\S]*?`;(?=const skin=)", capp)
print(m.group(0)[:800] if m else "NONE")

print("\n=== showInspect ===")
m = re.search(r"function showInspect\([^)]*\)\{[\s\S]*?\nfunction ", capp)
if not m:
    m = re.search(r"function showInspect\([^)]*\)\{[\s\S]{0,2000}", capp)
print((m.group(0) if m else "missing")[:1800])

print("\n=== modalMarkup inspect branch ===")
# find modal type inspect
for mm in re.finditer(r".{0,40}inspect.{0,120}", capp):
    s = mm.group(0).replace("\n", " ")
    if "modal" in s.lower() or "inspect-layout" in s or "showInspect" in s or "type:" in s:
        print(s[:200])

m = re.search(r"function modalMarkup\([^)]*\)\{[\s\S]{0,4000}", capp)
print("\nmodalMarkup head:\n", (m.group(0) if m else "missing")[:3500])

print("\n=== inspect CSS ===")
css = (G / "src/v44/cards.css").read_text(encoding="utf-8")
for i, line in enumerate(css.splitlines(), 1):
    if 440 <= i <= 470 or 1075 <= i <= 1110:
        print(f"{i}:{line}")

print("\n=== Diff size patch vs current app ===")
print("current", len(capp), "patch", len(papp))
# check if patch app is meant to replace
print("patch has v50?", "src/v50" in papp or "/v50/" in papp or "v50/" in papp)
print("import lines:")
for line in papp.splitlines()[:40]:
    if "import" in line or "v50" in line:
        print(line[:200])
