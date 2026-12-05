urls.push(asset(fallback));return [...new Set(urls.filter(Boolean))];
}

export function equipmentArtUrl(item){const _oa=OBJECT_ART?.[item?.id]||OBJECT_ART?.[item?.asset];if(_oa?.path)return _oa.path;
  if(!item) return '';
  if(item.image&&hasLocalAsset(item.image))return asset(item.image);
  const universe=(item.universe||String(item.id||'').split(':')[0]||'').toLowerCase();
  const world=worldAssetKey(item.universe||universe);
  const id=item.sourceId||String(item.id||'').split(':').pop();
  const key='equipment:'+universe+':'+id;
  if(mediaCache.has(key)) return mediaCa