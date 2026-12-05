# -*- coding: utf-8 -*-
from pathlib import Path
import re

def handlers(src):
    i = src.find("addEventListener('click'")
    chunk = src[i : i + 12000]
    return re.findall(r"a==='([^']+)'", chunk)

cur = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js").read_text(encoding="utf-8")
pat = Path(r"C:\Users\User\Downloads\KI_ARENA_V50_PATCH_COMBAT_AUDIO_EXTRACT\src\v40\app.js").read_text(encoding="utf-8")
hc, hp = handlers(cur), handlers(pat)
print("missing vs patch:", sorted(set(hp) - set(hc)))
print("extra vs patch:", sorted(set(hc) - set(hp)))
print("cur has settings/sound/close", "settings" in hc, "sound" in hc, "close" in hc)
# Find if settings appears later outside the 12k window
print("settings anywhere in cur click?", "a==='settings'" in cur)
print("close anywhere", "a==='close'" in cur)
print("export anywhere", "a==='export'" in cur)
