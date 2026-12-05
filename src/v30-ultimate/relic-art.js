/* Upgrade only the presentation of relics that still point to SVG icons.
   Existing illustrated WebPs remain untouched; no gameplay rules change. */
const BY_KEY = {
  ward:'bastion', cover:'guardian', bastion:'aegis', provoke:'thorn',
  inspire:'chorus', rally:'chorus', chorus:'chorus', aid:'lantern',
  mend:'renew', purify:'purity', heal:'lantern', regen:'renew',
  rupture:'eclipse', pierce:'glass', echo:'echo', retaliate:'return',
  weaken:'reaper', mark:'needle', expose:'lens', leech:'fang',
  burn:'ember', slow:'frost', haste:'clock', silence:'glass',
  drain:'fang', transfer:'shelter', sacrifice:'rebirth',
  slash:'eclipse', strike:'needle', shield:'bastion', revive:'rebirth',
  stun:'frost', chain:'storm', speed:'clock'
};
const KNOWN = new Set(Object.values(BY_KEY));
export function relicArtUltimate(relic) {
  if(relic?.asset?.endsWith('.webp')) return relic.asset;
  const op = relic?.params?.op || relic?.params?.type || relic?.type || '';
  const name = (relic?.name||'').toLowerCase();
  let key = BY_KEY[op] || (name.includes('retour')?'rebirth':name.includes('bouclier')?'bastion':name.includes('soin')?'renew':name.includes('vitesse')?'clock':'guardian');
  if(!KNOWN.has(key)) key='guardian';
  return `assets/v22/relics/${key}.webp`;
}
