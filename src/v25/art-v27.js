/** Original portrait overrides by person AND form, preserving the existing card layout. */
const n=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const styles=[
  ["BERSERK", "guts", /guerrier noir|dragon slayer/i, "assets/v27/portraits/guts-black-swordsman.webp"],
  ["BERSERK", "guts", /armure du berserker|armure guidée/i, "assets/v27/portraits/guts-berserker-armor.webp"],
  ["BERSERK", "griffith", /faucon de lumiere/i, "assets/v27/portraits/griffith-hawk.webp"],
  ["BERSERK", "griffith", /femto/i, "assets/v27/portraits/femto.webp"],
  ["JOJO", "jotaro kujo", /star platinum/i, "assets/v27/portraits/jotaro-star-platinum.webp"],
  ["JOJO", "jolyne cujoh", /stone free/i, "assets/v27/portraits/jolyne-stone-free.webp"],
  ["JOJO", "enrico pucci", /whitesnake/i, "assets/v27/portraits/pucci-whitesnake.webp"],
  ["JOJO", "enrico pucci", /made in heaven/i, "assets/v27/portraits/pucci-made-in-heaven.webp"],
  ["DB", "goku", /enfant.*aventure|adolescent.*tournoi/i, "assets/v27/portraits/goku-child.webp"],
  ["DB", "goku", /kaioken/i, "assets/v27/portraits/goku-kaioken.webp"],
  ["ONEPIECE", "monkey d luffy", /gear 4.*boundman/i, "assets/v27/portraits/luffy-gear4.webp"],
  ["ONEPIECE", "monkey d luffy", /gear 5|nika/i, "assets/v27/portraits/luffy-gear5.webp"],
 ];
export function art27(card){if(!card)return null;const nname=n(card.name),form=n(card.form);for(const [world,person,pattern,asset] of styles){if(card.universe===world&&nname.includes(person)&&pattern.test(form))return asset;}return null;}
