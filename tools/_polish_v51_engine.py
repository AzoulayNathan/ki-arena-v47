from pathlib import Path
p = Path("src/v40/engine.js")
t = p.read_text(encoding="utf-8")
t = t.replace(
    "strength:(e.strength||1)*(g.finish==='gold'?1.1:1)",
    "strength:(e.strength||1)*finishMultiplier(g.finish)",
)
t = t.replace(
    "(u.finish==='gold'?12:u.finish==='white'?4:0)",
    "(u.finish==='infinite'?20:u.finish==='ultimate'?16:u.finish==='gold'?12:u.finish==='white'?4:0)",
)
t = t.replace(
    "(it.finish==='gold'?10:0)",
    "(it.finish==='infinite'?16:it.finish==='ultimate'?13:it.finish==='gold'?10:0)",
)
old = "for(const g of gear)out.push({id:g.id,type:'gear',cost:22+RARITIES.indexOf(g.rarity)*14,"
new = "for(const g of gear)out.push({id:g.id,type:'gear',cost:Math.max(25,22+RARITIES.indexOf(g.rarity)*14),"
if old not in t:
    raise SystemExit("makeStock gear cost not found")
t = t.replace(old, new, 1)
p.write_text(t, encoding="utf-8")
print("ok")
