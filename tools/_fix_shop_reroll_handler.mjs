import fs from 'fs';
const path = 'src/v40/app.js';
let t = fs.readFileSync(path, 'utf8');
if (t.includes("a==='shop-reroll'")) {
  // may be UI only — check for handler shape
  if (t.includes("if(a==='shop-reroll')")) {
    console.log('handler already present');
    process.exit(0);
  }
}
const i = t.indexOf("if(a==='buy')");
if (i < 0) {
  console.error('buy handler not found');
  process.exit(1);
}
const insert =
  "if(a==='shop-reroll'){const cost=E.shopRerollPrice(R());if(perform(()=>E.rerollShop(R()))){toast('Étalage renouvelé · −'+cost+'ẑ');cue('click')} else toast('Pas assez de zénis pour relancer.');return}";
t = t.slice(0, i) + insert + t.slice(i);
fs.writeFileSync(path, t);
console.log('handler inserted at', i);
