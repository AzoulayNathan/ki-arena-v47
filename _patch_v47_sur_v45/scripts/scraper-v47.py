#!/usr/bin/env python3
"""Resume the supplied V44 discovery cache; prepare a complete, prioritized V47 review.
No unreviewed web image is automatically marked approved. Original game objects may have no canon image."""
import argparse, csv, hashlib, importlib.util, json, subprocess, sys
from pathlib import Path
from collections import defaultdict, Counter
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('pipeline', ROOT/'scripts/sources-art-v44.py')
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
OUT=ROOT/'data/REPORTS_V47';OUT.mkdir(parents=True,exist_ok=True)
def audit():
 subprocess.run(['node','scripts/catalog-v47.mjs'],cwd=ROOT,check=True)
 cards=json.loads((OUT/'catalog.json').read_text(encoding='utf-8'));meta={};dupes=defaultdict(list)
 from PIL import Image
 for c in cards:
  path=ROOT/c['effectiveImage']
  if path not in meta:
   try:
    with Image.open(path) as im: wh=im.size;im.verify()
    meta[path]=(True,wh,hashlib.sha256(path.read_bytes()).hexdigest())
   except Exception:meta[path]=(False,(0,0),'')
  valid,wh,h=meta[path]
  if h:dupes[h].append(c['id'])
 rows=[]
 for c in cards:
  valid,wh,h=meta[ROOT/c['effectiveImage']];status=c['effectiveStatus'];flags=[]
  if not valid:flags.append('MISSING_OR_BAD_FILE')
  if valid and min(wh)<140:flags.append('LOW_RESOLUTION')
  if h and len(dupes[h])>1:flags.append('DUPLICATE_IMAGE')
  if status in ('ORIGINAL_DESIGNED','EDITORIAL_ATLAS_COMPOSITION','EDITORIAL_FRUIT_NOT_CANON'):flags.append('ILLUSTRATION_NOT_CANONICAL')
  if 'IDENTITY_REFERENCE' in status:flags.append('FORM_TO_CHECK')
  if status=='SOURCE_CANDIDATE_LOCAL':flags.append('SOURCE_RIGHTS_UNVERIFIED')
  rows.append(dict(id=c['id'],universe=c['universe'],name=c['name'],form=c.get('form',''),category=c.get('category','personnage'),path=c['effectiveImage'],status=status,size=f'{wh[0]}x{wh[1]}',flags='|'.join(flags)))
 with (OUT/'audit-images.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';');w.writeheader();w.writerows(rows)
 print('Audit',len(rows),dict(Counter(f for r in rows for f in r['flags'].split('|') if f)),flush=True)
 return cards,rows
def mark_generic():
 # Flag any identical downloaded candidate reused across several unrelated card IDs.
 # Do not delete the source cache; reject from recommendations and regenerate a review report.
 results=M.read(M.DATA/'candidates.json',{});byhash=defaultdict(set);cache={}
 for ls in results.values():
  for c in ls:
   p=M.DATA/str(c.get('preview',''))
   if not p.is_file():continue
   if p not in cache:cache[p]=hashlib.sha256(p.read_bytes()).hexdigest()
   byhash[cache[p]].update(c.get('ids',[]))
 rejected=[];count=0
 for gid,ls in results.items():
  keep=[]
  for c in ls:
   p=M.DATA/str(c.get('preview',''))
   if p in cache and len(byhash[cache[p]])>1:
    rejected.append(dict(group=gid,ids=c.get('ids',[]),title=c.get('title',''),reason='DUPLICATE_SOURCE_REVIEW',preview=c.get('preview','')))
   else:keep.append(c)
  results[gid]=keep;count+=len(keep)
 M.dump(M.DATA/'candidates.json',results)
 M.dump(OUT/'candidate-duplicates.json',rejected)
 print('Candidates retained',count,'duplicate candidates deferred',len(rejected),flush=True)
 return results
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--run',action='store_true',help='discover, stage, review')
 p.add_argument('--audit',action='store_true')
 p.add_argument('--review',action='store_true')
 p.add_argument('--apply',type=Path)
 p.add_argument('--world',choices=['all',*M.WIKI],default='all')
 p.add_argument('--limit',type=int,default=6000)
 p.add_argument('--delay',type=float,default=1.2)
 p.add_argument('--previews-per-group',type=int,choices=[1,2,3],default=2)
 p.add_argument('--refresh',action='store_true')
 p.add_argument('--all-cards',action='store_true',help='also inspect good local portraits')
 a=p.parse_args()
 cards,rows=audit()
 # Enrich existing source rows with exact forms without changing stable hero group IDs.
 for c in cards:
  if c['id'] in M.CARDS:
   M.CARDS[c['id']].update({k:c[k] for k in ('name','form','portrait','artStatus','sourceId','isDevilFruit','sourceCanonStatus') if k in c})
 groups=M.plan();prior={r['id']:r['flags'] for r in rows}
 groups.sort(key=lambda g:(not any(prior.get(i) for i in g['ids']),g['universe'],g['query']))
 active=[g for g in groups if a.all_cards or any(prior.get(i) for i in g['ids'])]
 if a.apply:
  failed=M.apply(a.apply)
  audit()
  if failed:return 2
 if a.run:
  mark_generic()
  a.search_fallback=True;a.include_editorial=False
  M.discover(a,active)
  M.stage(a,active)
  mark_generic()
  M.review(groups);M.coverage(groups)
 elif a.review:
  M.review(groups);M.coverage(groups)
 print('Original objects remain in original-art-queue.csv; use an authorized individual illustration for each.')
 return 0
if __name__=='__main__':sys.exit(main())
