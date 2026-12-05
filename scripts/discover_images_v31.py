#!/usr/bin/env python3
"""Discover possible canonical character images via public MediaWiki APIs.
No copyrighted image download or automatic replacement. Human confirmation of
identity, form, image license and permission is required before integration.

Run in a network-enabled environment:
  python -m pip install requests
  python scripts/discover_images_v31.py --world JOJO --limit 20
  python scripts/discover_images_v31.py --limit 3136 --delay 1.0
"""
import argparse,csv,time,random,json
from pathlib import Path
import requests
ROOT=Path(__file__).resolve().parent.parent
SOURCES={
 'DB':'https://dragonball.fandom.com/api.php',
 'HXH':'https://hunterxhunter.fandom.com/api.php',
 'NARUTO':'https://naruto.fandom.com/api.php',
 'ONEPIECE':'https://onepiece.fandom.com/api.php',
 'JOJO':'https://jojowiki.com/api.php',
 'BERSERK':'https://berserk.fandom.com/api.php',
}
def discover(session,api,name):
 response=session.get(api,params={'action':'query','generator':'search','gsrsearch':name,'gsrnamespace':0,'gsrlimit':5,'prop':'pageimages|info','piprop':'thumbnail|name','pithumbsize':600,'inprop':'url','format':'json','formatversion':2},timeout=12)
 response.raise_for_status();raw=response.json()
 return [{'page':p.get('title',''),'page_url':p.get('fullurl',''),'thumbnail_url':p.get('thumbnail',{}).get('source',''),'image_name':p.get('pageimage',''),'license_verified':'NON','human_identity_verified':'NON'} for p in raw.get('query',{}).get('pages',[]) if p.get('thumbnail')]
def main():
 pa=argparse.ArgumentParser();pa.add_argument('--world',choices=list(SOURCES));pa.add_argument('--limit',type=int,default=3136);pa.add_argument('--delay',type=float,default=1.1);pa.add_argument('--out',type=Path,default=ROOT/'data/REPORTS_V31/CANDIDATS_SCRAPE_SOURCES.csv');args=pa.parse_args()
 inp=ROOT/'data/REPORTS_V31/RECHERCHE_VISUELS_CANON_V31.csv'
 with inp.open(encoding='utf-8-sig') as f:cards=list(csv.DictReader(f,delimiter=';'))
 if args.world:cards=[c for c in cards if c['univers']==args.world]
 s=requests.Session();s.headers.update({'User-Agent':'KI-Arena-local-fan-game-asset-audit/31 (human review required)'})
 args.out.parent.mkdir(parents=True,exist_ok=True)
 fields=['id','universe','name','form','source_page','source_image','source_thumbnail','licence_confirmee','identite_verifiee','statut','erreur']
 with args.out.open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=fields,delimiter=';');w.writeheader()
  for i,c in enumerate(cards[:args.limit],1):
   try:
    candidates=discover(s,SOURCES[c['univers']],c['nom'])
    for x in candidates:
     w.writerow({'id':c['id'],'universe':c['univers'],'name':c['nom'],'form':c['forme'],'source_page':x['page_url'],'source_image':x['image_name'],'source_thumbnail':x['thumbnail_url'],'licence_confirmee':'NON','identite_verifiee':'NON','statut':'CANDIDAT_A_VALIDER'})
    if not candidates:w.writerow({'id':c['id'],'universe':c['univers'],'name':c['nom'],'form':c['forme'],'statut':'AUCUN_CANDIDAT'})
   except Exception as e:
    w.writerow({'id':c['id'],'universe':c['univers'],'name':c['nom'],'form':c['forme'],'statut':'ECHEC_RECHERCHE','erreur':str(e)[:180]})
   if i%20==0:print(i,'/',min(args.limit,len(cards)),'searched')
   f.flush();time.sleep(max(0,args.delay)+random.random()*.2)
 print('Saved source discovery results',args.out)
if __name__=='__main__':main()
