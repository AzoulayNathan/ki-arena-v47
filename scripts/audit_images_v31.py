#!/usr/bin/env python3
"""Exhaustive TECHNICAL audit of images in the installed KI ARENA catalog.
Does not claim that a readable file is canonically correct.
"""
import csv,json,hashlib,collections
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parent.parent
reports=root/'data/REPORTS_V31';reports.mkdir(parents=True,exist_ok=True)
items=json.loads((reports/'EFFECTIVE_PATHS.json').read_text())
known={}
p=root/'data/REPORTS_V30/ERREURS_VISUELLES_CONFIRMEES.csv'
if p.exists():
 with p.open(encoding='utf-8-sig') as f:
  for r in csv.DictReader(f,delimiter=';'):
   known[r['id']]=r['probleme']
print('checking',len(items),'card images')
file_cache={};hash_to_cardids=collections.defaultdict(list)
for row in items:
 rel=row['path'];p=root/rel if rel else None
 if not rel or not p.is_file():
  row.update(exists='NON',valid='NON',dimensions='',sha256='',issue='ABSENT',action='RECUPERER')
  continue
 if rel not in file_cache:
  try:
   with Image.open(p) as im:
    w,h=im.size;fmt=im.format;im.verify()
   hsh=hashlib.sha256(p.read_bytes()).hexdigest()
   file_cache[rel]=(True,f'{w}x{h}',hsh,fmt)
  except Exception as e:file_cache[rel]=(False,'','',type(e).__name__)
 valid,dimensions,sha,fmt=file_cache[rel]
 row.update(exists='OUI',valid='OUI' if valid else 'NON',dimensions=dimensions,sha256=sha)
 row['issue']=''
 if not valid:row['issue']='ILLISIBLE'
 elif row['id'] in known and 'V31' not in row['status']:
  row['issue']='HORS_SUJET_CONFIRME: '+known[row['id']]
 elif row['status'].startswith('FALLBACK_'):
  row['issue']='ILLUSTRATION_DE_SECOURS_NON_CANON'
 elif row['status'] in ('UNVERIFIED','REVIEW','FILE_EXISTS_UNVERIFIED'):
  row['issue']='CORRESPONDANCE_CANON_A_VERIFIER'
 elif 'ORIGINAL' in row['status']:
  row['issue']='ILLUSTRATION_ORIGINALE_NON_OFFICIELLE'
 if sha:hash_to_cardids[sha].append(row['id'])
 row['action']='REMPLACER' if row['issue'].startswith('HORS_SUJET') or not valid else ('VALIDER_CANON' if 'VERIFIER' in row['issue'] or 'SECOURS' in row['issue'] else 'CONSERVER_ET_NOTER_ORIGINE')

dup={h:ids for h,ids in hash_to_cardids.items() if len(ids)>1}
for r in items:r['duplicate_count']=len(hash_to_cardids.get(r['sha256'],[])) if r['sha256'] else 0
fields=['id','world','category','name','form','rarity','path','status','exists','valid','dimensions','duplicate_count','issue','action','sha256']
with (reports/'AUDIT_4867_IMAGES_V31.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields,delimiter=';',extrasaction='ignore');w.writeheader();w.writerows(items)
with (reports/'DOUBLONS_BINAIRES_V31.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';');w.writerow(['sha256','cartes','ids']);
 for h,ids in sorted(dup.items(),key=lambda x:-len(x[1])):w.writerow([h,len(ids),' | '.join(ids)])
with (reports/'RECHERCHE_VISUELS_CANON_V31.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';');w.writerow(['id','univers','nom','forme','recherche_suggeree','image_actuelle','source_suggeree','statut','licence_confirmee','valide_manuellement']);
 sources={'DB':'Dragon Ball Wiki','HXH':'Hunter x Hunter Wiki','NARUTO':'Narutopedia','ONEPIECE':'One Piece Wiki','JOJO':'JoJo Wiki','BERSERK':'Berserk Wiki'}
 for r in items:
  if r['category']!='personnage':continue
  w.writerow([r['id'],r['world'],r['name'],r['form'],(r['name']+' '+r['form']+' '+sources[r['world']]+' personnage portrait').strip(),r['path'],sources[r['world']],r['issue'],'NON','NON'])
counts={'cards_total':len(items),'characters':sum(x['category']=='personnage' for x in items),'equipment':sum(x['category'] not in ('personnage','relique') for x in items),'relics':sum(x['category']=='relique' for x in items),'file_missing':sum(x['exists']=='NON' for x in items),'file_invalid':sum(x['valid']=='NON' for x in items),'distinct_image_files':len(file_cache),'exact_duplicate_hash_groups':len(dup),'cards_with_duplicate_file_content':sum(x['duplicate_count']>1 for x in items),'confirmed_wrong_remaining':sum(x['issue'].startswith('HORS_SUJET') for x in items),'stylized_v31_items':sum(x['status']=='ORIGINAL_STYLIZED_V31' for x in items),'new_v31_hero_portraits':sum(x['status']=='ORIGINAL_ILLUSTRATION_V31' for x in items),'fallback_heroes':sum('SECOURS_NON_CANON' in x['issue'] for x in items),'canonical_verification_not_complete':True}
counts['by_universe']={w:dict(collections.Counter(x['category'] for x in items if x['world']==w)) for w in ['DB','HXH','NARUTO','ONEPIECE','JOJO','BERSERK']}
(reports/'BILAN_VERIFICATION_V31.json').write_text(json.dumps(counts,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(counts,ensure_ascii=False,indent=2))
