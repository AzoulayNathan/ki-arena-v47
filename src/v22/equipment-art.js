const clean=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
/** Category pictograms for gear / relics — not photo illustrations. */
export function equipmentIcon(g){
  if(g?.image)return g.image;
  if(g?.asset&&(g.category==='relique'||g._relic))return g.asset;
  if(g?.icon)return g.icon;
  const n=clean(g?.name),cat=g?.category;
  if(cat==='relique'){
    const v=clean(g?.visual||g?.params?.visual||'');
    if(v){
      for(const path of ['assets/v22/relics/'+v+'.webp','assets/v22/relics/'+v+'.svg','assets/v24/icons/'+v+'.svg']){
        if(path)return path;
      }
    }
    return 'assets/v22/relics/guardian.svg';
  }
  if(cat==='armure'){
    if(/casque|heaume|masque|helmet|mask|coiffe/.test(n))return 'assets/v22/equipment/helm.svg';
    if(/cape|manteau|cloak|cape|habit|robe/.test(n))return 'assets/v22/equipment/cloak.svg';
    if(/bouclier|shield|pavois|ecu/.test(n))return 'assets/v22/equipment/shield.svg';
    if(/gant|brassard|gantele|gauntlet|mitaine/.test(n))return 'assets/v22/equipment/gauntlet.svg';
    return 'assets/v22/equipment/armor.svg';
  }
  if(cat==='consommable'){
    if(/bombe|grenade|explos|mine/.test(n))return 'assets/v22/equipment/orb.svg';
    if(/ration|pain|viande|nourriture|fruit/.test(n))return 'assets/v22/equipment/ration.svg';
    return 'assets/v22/equipment/heal.svg';
  }
  if(cat==='outil'){
    if(/lunette|scope|lentille|oeil|oeil/.test(n))return 'assets/v22/equipment/lens.svg';
    if(/boussole|carte|compas|map/.test(n))return 'assets/v22/equipment/compass.svg';
    return 'assets/v22/equipment/tool.svg';
  }
  // armes
  if(/shuriken|etoile|cartes/.test(n))return 'assets/v22/equipment/star.svg';
  if(/fusil.*assaut|mitraill/.test(n))return 'assets/v22/equipment/assault.svg';
  if(/fusil|carabine/.test(n))return 'assets/v22/equipment/rifle.svg';
  if(/laser|ray/.test(n))return 'assets/v22/equipment/blaster.svg';
  if(/pistolet/.test(n))return 'assets/v22/equipment/gun.svg';
  if(/epee|sabre|lame|katana|yoru|kunai|couteau|dragon.?slayer/.test(n))return 'assets/v22/equipment/blade.svg';
  if(/baton|canne|nunchaku|tonfa|hallebarde|lance/.test(n))return 'assets/v22/equipment/staff.svg';
  if(/yo.yo|bombe|grenade|chakram/.test(n))return 'assets/v22/equipment/orb.svg';
  if(/arc|arbalete|bow/.test(n))return 'assets/v22/equipment/bow.svg';
  if(/hache|axe|marteau|masse|hammer/.test(n))return 'assets/v22/equipment/hammer.svg';
  return 'assets/v22/equipment/weapon.svg';
}
