# -*- coding: utf-8 -*-
"""Keep V44 card visual design, adapted onto V28 v21-face template. Open browser when ready."""
from __future__ import annotations
from pathlib import Path

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
css_path = V44 / "src/v44/cards.css"
css = css_path.read_text(encoding="utf-8")

ADAPT = r"""

/* ============================================================
   V44 DESIGN kept → adapted on V28 template (.v21-face)
   Source look: game.css .card / .r-* / .f-* (7 rarities + finishes)
   Structure: V28 arcade face (v21-face + v24 layers)
   ============================================================ */

/* Align V28 face rarity vars with V44 game.css palette */
.v21-face.rarity-common,.v21-face.rarity7-common{--rarity:#bcc5d4!important;--glow:#aab8d725}
.v21-face.rarity-uncommon,.v21-face.rarity7-uncommon{--rarity:#6edf99!important;--glow:#50ff992b}
.v21-face.rarity-rare,.v21-face.rarity7-rare{--rarity:#64c3ff!important;--glow:#40aaff55}
.v21-face.rarity-super_rare,.v21-face.rarity7-super_rare{--rarity:#ca8dff!important;--glow:#ad50ff66}
.v21-face.rarity-epic,.v21-face.rarity7-epic{--rarity:#ff5064!important;--glow:#e7205266}
.v21-face.rarity-legendary,.v21-face.rarity7-legendary{--rarity:#ffda7e!important;--glow:#ffa62d88}
.v21-face.rarity-divine,.v21-face.rarity7-divine{--rarity:#fff6e3!important;--glow:#d6c3ff99}

/* Frame / glow like V44 .card */
.v21-face{
  border-color:var(--rarity)!important;
  box-shadow:
    0 0 0 2px #08122c,
    inset 0 0 0 2px #ffffff20,
    0 4px 15px #0008,
    0 0 12px var(--glow,transparent)!important;
}
.v21-face.rarity-legendary,.v21-face.rarity7-legendary{
  border-width:3px!important;
  box-shadow:0 0 0 1px #fff3bd,0 0 15px #efb2487b,0 7px 20px #0008!important;
}
.v21-face.rarity-divine,.v21-face.rarity7-divine{
  border-width:3px!important;
  box-shadow:0 0 0 1px #fff,0 0 19px #d2bcff94,0 7px 20px #0008!important;
}
.v21-face.rarity-epic .v21-rarity-fx,
.v21-face.rarity7-epic .v21-rarity-fx{
  box-shadow:inset 0 0 13px #ff184570!important;
}
.v21-face.rarity-super_rare .v21-rarity-fx,
.v21-face.rarity7-super_rare .v21-rarity-fx{
  box-shadow:inset 0 0 18px #ad50ff44,0 0 14px #ca8dff33!important;
  background:radial-gradient(circle at 30% 20%,#ca8dff30,transparent 55%)!important;
}
.v21-face.rarity-divine .v21-rarity-fx,
.v21-face.rarity7-divine .v21-rarity-fx{
  opacity:.9!important;
  background:linear-gradient(110deg,transparent 20%,#fff5b244,#e6ceff66,transparent 75%)!important;
  animation:foil 4s ease-in-out infinite;
}
.v21-face.rarity-legendary .v21-rarity-fx,
.v21-face.rarity7-legendary .v21-rarity-fx{
  animation:foil 6s ease-in-out infinite;
}

/* Finishes V44 (noire / blanche / dorée) on V28 face */
.v21-face.finish-black{
  --frame:#15202b!important;
  background:#080e1d!important;
}
.v21-face.finish-white{
  --frame:#e8e8ed!important;
  --copy:#15213c!important;
  background:#e8e8ed!important;
}
.v21-face.finish-white .v21-card-copy{
  background:linear-gradient(transparent,#e9e9efed 35%,#e0e4eb 75%)!important;
}
.v21-face.finish-white .v21-card-copy>strong{
  color:#15213c!important;
  text-shadow:0 1px #fff!important;
}
.v21-face.finish-white .v21-card-form{color:#2d3c59!important}
.v21-face.finish-gold{
  --frame:#ffe2a1!important;
  box-shadow:0 0 0 2px #f0bf5f,0 0 18px #f5bb5166!important;
  border-color:#ffe2a1!important;
}
.v21-face.finish-gold .v21-card-copy{
  border-bottom:3px solid #e8b254;
}
.v21-face.finish-gold .v22-special-mark{
  background:#302210ed!important;
  color:#ffe69a!important;
  border:1px solid #ffe19a!important;
}

/* Top rarity pill like V44 card-rarity */
.v21-face .v21-card-top{
  z-index:7!important;
}
.v21-face .v21-card-top>span{
  border:1px solid var(--rarity)!important;
  background:#091327ed!important;
  color:var(--rarity)!important;
  border-radius:3px!important;
  padding:3px 6px!important;
  font-size:clamp(6px,5.1cqw,11px)!important;
  font-style:italic!important;
  letter-spacing:.04em!important;
  text-transform:uppercase!important;
}
.v21-face.finish-white .v21-card-top>span{
  background:#eef2f8cc!important;
}

/* Stats chips — V44 card-stats spirit */
.v21-face .v21-card-stats>b,
.v21-face .v21-card-stats>small{
  border:1px solid #aebede66!important;
  border-radius:4px!important;
  background:#142548d9!important;
  padding:3px 5px!important;
}
.v21-face .v21-hp{
  background:#8b2c45dd!important;
  border-color:#ef9ca577!important;
}
.v21-face.finish-white .v21-card-stats>b,
.v21-face.finish-white .v21-card-stats>small{
  background:#f2f5fbdb!important;
  color:#1f2940!important;
}

/* Reveal / pick uses V28 face with V44 glow */
.pick-reveal .v21-face{
  width:clamp(200px,25vw,310px)!important;
  box-shadow:0 0 0 2px var(--rarity),0 0 80px var(--glow),0 25px 80px #000!important;
}

/* Ensure solo / map / combat / packs all inherit same adapted face */
.pre-team .v21-face,
.map-roster .v21-face,
.fighter .v21-face,
.reward-option .v21-face,
.shop-offer .v21-face,
.pack-result .v21-face,
.inventory-gear .v21-face,
.collection-grid .v21-face,
.mini-team .v21-face,
.duel-card .v21-face{
  /* same template everywhere */
}
"""

marker = "V44 DESIGN kept → adapted on V28 template"
if marker not in css:
    # Update header comment
    css = css.replace(
        "/* KI ARENA V44 — V30 tmpl face + 7 rarities + UI */",
        "/* KI ARENA V44 — V28 face template + V44 designs adapted (7 rarities / finishes / UI) */",
        1,
    )
    css_path.write_text(css + ADAPT, encoding="utf-8")
    print("appended V44-on-V28 design adapt")
else:
    print("adapt already present")

# Ensure FACE_DESIGN marker in cards.js
cj_path = V44 / "src/v21/cards.js"
cj = cj_path.read_text(encoding="utf-8")
if "v28-readapt-v44" not in cj:
    cj = "/* FACE_DESIGN=v28-tmpl + v44-design-adapt */\n" + cj
    cj_path.write_text(cj, encoding="utf-8")
else:
    cj = cj.replace(
        "/* FACE_DESIGN=v28-readapt-v44-7r */",
        "/* FACE_DESIGN=v28-tmpl + v44-design-adapt-7r */",
        1,
    )
    cj_path.write_text(cj, encoding="utf-8")
print("cards.js marker ok")

# index already links game.css + face bundle + cards.css — good
idx = (V44 / "index.html").read_text(encoding="utf-8")
assert "v30-face-bundle.css" in idx and "cards.css" in idx and "game.css" in idx
print("index css chain ok")
print("READY")
