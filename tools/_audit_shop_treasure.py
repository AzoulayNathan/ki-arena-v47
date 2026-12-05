# -*- coding: utf-8 -*-
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
eng = (G / "src/v40/engine.js").read_text(encoding="utf-8")
app = (G / "src/v40/app.js").read_text(encoding="utf-8")

for name in [
    "enterNode",
    "buildShop",
    "shopStock",
    "stock",
    "treasure",
    "reward",
    "completeBattle",
    "equip",
    "unequip",
    "sell",
]:
    idxs = [m.start() for m in re.finditer(re.escape(name), eng)]
    print(name, "count", len(idxs))

print("\n=== enterNode ===")
m = re.search(r"export function enterNode\([\s\S]{0,2500}", eng)
print(m.group(0)[:2400] if m else "missing")

print("\n=== shop stock generation ===")
for m in re.finditer(r".{0,80}stock.{0,200}", eng):
    s = m.group(0).replace("\n", " ")
    if "shop" in s.lower() or "phase" in s or "map" in s:
        print(s[:280])

print("\n=== treasure / reward offers ===")
for m in re.finditer(r".{0,60}(treasure|offers|reward|heal|relic).{0,180}", eng):
    s = m.group(0).replace("\n", " ")
    if any(k in s for k in ["phase", "kind", "coins", "hidden", "token"]):
        print(s[:300])

print("\n=== equip/unequip full ===")
m = re.search(r"export function equip\([\s\S]*?export function ", eng)
print((m.group(0) if m else "")[:1200])
m = re.search(r"export function unequip\([\s\S]*?export function ", eng)
print((m.group(0) if m else "")[:600])

print("\n=== unit() ===")
m = re.search(r"export function unit\([\s\S]{0,500}", eng)
print(m.group(0) if m else "")

print("\n=== shop-heal / buy / leave handlers app ===")
for pat in ["shop-heal", "a==='buy'", "a==='sell'", "a==='reward'", "phase==='treasure'", "phase==='shop'"]:
    m = re.search(re.escape(pat) + r"[\s\S]{0,400}", app)
    print("---", pat)
    print((m.group(0) if m else "missing")[:350])

print("\n=== run() phases ===")
m = re.search(r"function run\([\s\S]{0,800}", app)
print(m.group(0) if m else "")
