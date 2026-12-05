/** KI ARENA V32: clearly marked original stylized replacements, not official character art. */
export const PORTRAIT_ART_V32 = {
  "DB:db-arale-norimaki-base": "assets/v32/portraits/db/db-arale-norimaki-base.webp",
  "DB:db-dium-base": "assets/v32/portraits/db/db-dium-base.webp",
  "HXH:hxh-cheadle-yorkshire-source": "assets/v32/portraits/hxh/hxh-cheadle-yorkshire-source.webp",
  "HXH:hxh-baise-source": "assets/v32/portraits/hxh/hxh-baise-source.webp",
  "HXH:hxh-knuckle-bine-base": "assets/v32/portraits/hxh/hxh-knuckle-bine-base.webp",
  "HXH:hxh-uvogin-base": "assets/v32/portraits/hxh/hxh-uvogin-base.webp",
  "NARUTO:naruto-motoi-base": "assets/v32/portraits/naruto/naruto-motoi-base.webp",
  "JOJO:jojo-sale-kraft-work": "assets/v32/portraits/jojo/jojo-sale-kraft-work.webp"
};
export function art32(card){return PORTRAIT_ART_V32[card?.id]||null;}
