# -*- coding: utf-8 -*-
from pathlib import Path
import re

G = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
# Find portrait assignment in v25 catalog
cat = (G / "src/v25/catalog.js").read_text(encoding="utf-8")
for pat in ["portrait", "assets/v25", "assets/v40", "portraits/"]:
    print(pat, cat.count(pat))
# show function that builds hero
for key in ["function registry25", "portrait:", "face:", "art:"]:
    i = cat.find(key)
    print(key, i)
    if i >= 0:
        print(cat[i : i + 600])
        print("---")

# Check a few PORTRAITS40 vs v25 equivalent existence
por = (G / "src/v40/portraits.js").read_text(encoding="utf-8")
# map id -> path
pairs = re.findall(r'"((?:DB|HXH|NARUTO|ONEPIECE|JOJO|BERSERK):[^"]+)":\{"path":"([^"]+)"', por)
print("pairs", len(pairs))
# Try derive v25 path from id: BERSERK:berserk-adonis-fils-de-julius -> assets/v25/portraits/berserk/adonis-fils-de-julius.webp
world_slug = {
    "DB": "db",
    "ONEPIECE": "onepiece",
    "NARUTO": "naruto",
    "HXH": "hxh",
    "JOJO": "jojo",
    "BERSERK": "berserk",
}
v25_ok = 0
v40_ok = 0
both = 0
only_v25 = 0
samples = []
for hid, p40 in pairs[:]:
    uni = hid.split(":")[0]
    slug = world_slug.get(uni, uni.lower())
    # strip universe prefix from local id
    local = hid.split(":", 1)[1]
    # remove world prefix like berserk-, db-, etc.
    for pref in ["berserk-", "db-", "hxh-", "naruto-", "onepiece-", "jojo-"]:
        if local.startswith(pref):
            local2 = local[len(pref) :]
            break
    else:
        local2 = local
    cand = G / f"assets/v25/portraits/{slug}/{local2}.webp"
    # also try without -base/-source suffix variants
    alts = [cand]
    for suf in ["-base", "-source"]:
        if local2.endswith(suf):
            alts.append(G / f"assets/v25/portraits/{slug}/{local2[: -len(suf)]}.webp")
    v25_exists = any(a.exists() for a in alts)
    v40_exists = (G / p40).exists()
    if v40_exists:
        v40_ok += 1
    if v25_exists:
        v25_ok += 1
    if v25_exists and v40_exists:
        both += 1
    if v25_exists and not v40_exists:
        only_v25 += 1
        if len(samples) < 5:
            samples.append((hid, str(next(a for a in alts if a.exists()))))

print("v40_ok", v40_ok, "v25_ok", v25_ok, "both", both, "only_v25", only_v25)
print("samples only_v25", samples)

# hydrateCards21 still called?
app = (G / "src/v40/app.js").read_text(encoding="utf-8")
print("hydrateCards21 calls", len(re.findall(r"hydrateCards21\(", app)))
print("cardMarkup21 calls", len(re.findall(r"cardMarkup21\(", app)))
