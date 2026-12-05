# -*- coding: utf-8 -*-
from pathlib import Path
import re, subprocess

eng_p = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\engine.js")
pat_p = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\_patch_v45_extract\src\v40\engine.js")
eng = eng_p.read_text(encoding="utf-8")
pat = pat_p.read_text(encoding="utf-8") if pat_p.exists() else ""

# show patch equippedCard
m = re.search(r"export function equippedCard\(r,u\)\{[\s\S]*?\n\}", pat)
print("PATCH equippedCard:")
print(m.group(0) if m else "NONE")
print("---")
m2 = re.search(r"export function equippedCard\(r,u\)\{[\s\S]*?\n\}", eng)
print("CURRENT equippedCard:")
print(m2.group(0) if m2 else "NONE")
