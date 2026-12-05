#!/usr/bin/env python3
"""Low-cost asset discovery and reviewed import. No Google Images scraping; no key.
Only imports explicitly approved images. Use sources that permit your intended use.
Network needed for --discover and remote approved images; --plan works offline.
"""
from pathlib import Path
from collections import defaultdict, Counter
from urllib.parse import urlparse, quote
import argparse, csv, difflib, hashlib, html, io, json, os, re, time, unicodedata
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data/REPORTS_V44'; DATA.mkdir(parents=True,exist_ok=True); CACHE=DATA/'cache'; CACHE.mkdir(exist_ok=True,parents=True)
CAT=json.loads((ROOT/'data/REPORTS_V43/catalog-input.json').read_text(encoding='utf-8')); CARDS={c['id']:c for c in CAT['items']+CAT['relics']+CAT['heroes']}; HEROES={c['id'] for c in CAT['heroes']}
for h in json.loads((DATA/'hero-metadata.json').read_text(encoding='utf-8')) if (DATA/'hero-metadata.json').exists() else []:
 if h['id'] in HEROES:CARDS[h['id']].update(h)
OBJECTS={r['id']:r for r in json.loads((ROOT/'data/REPORTS_V43/object-art.json').read_text(encoding='utf-8'))} if (ROOT/'data/REPORTS_V43/object-art.json').exists() else {}
WIKI={'DB':['https://dragonball.fandom.com/api.php','https://dragonball.fandom.com/fr/api.php'],'ONEPIECE':['https://onepiece.fandom.com/api.php','https://onepiece.fandom.com/fr/api.php'],'NARUTO':['https://naruto.fandom.com/api.php','https://naruto.fandom.com/fr/api.php'],'HXH':['https://hunterxhunter.fandom.com/api.php','https://hunterxhunter.fandom.com/fr/api.php'],'JOJO':['https://jojowiki.com/api.php','https://jojo.fandom.com/fr/api.php'],'BERSERK':['https://berserk.fandom.com/api.php','https://berserk.fandom.com/fr/api.php']}
OP='https://www.onepieceapi.com/api/'
ALIASES={'Épée Z':'Z Sword','Bâton magique':'Power Pole','Épée de Trunks':'Future Trunks Sword','Haricot Senzu':'Senzu Bean','Senzu partagé':'Senzu Bean','Bulma’s Dragon Radar':'Dragon Radar','Bulma’s Dragon Radar':'Dragon Radar','Armure de combat Saiyan':'Battle Armor','Casque-lame de Chi-Chi':'Chi-Chi Helmet','Katana de Yajirobé':'Yajirobe Katana','Bashō-sen':'Bansho Fan','Détecteur de puissance':'Scouter','Scouter de Raditz':'Scouter','Éventail Gunbai':'Gunbai','Fûma shuriken':'Fuma Shuriken','Shuriken Fūma':'Fuma Shuriken','Lames d’Asuma':'Chakra Blade','Kunai de Minato':'Flying Thunder God Kunai','Kunai Hiraishin':'Flying Thunder God Kunai','Kusanagi':'Sword of Kusanagi (Orochimaru)','Épée de Kusanagi':'Sword of Kusanagi (Orochimaru)','Épée de Suigetsu':'Kubikiribocho','Fauchon de Hidan':'Triple-Bladed Scythe','Yo-yos de Killua':'Killua Yo-Yo','Aiguilles d’Illumi':'Illumi Needles','Canne à pêche de Gon':'Gon Fishing Rod','Grand calumet de Morel':'Morel Pipe','Licence Hunter':'Hunter License','Pierre Blue Planet':'Blue Planet','Carte Breath of Archangel':'Breath of Archangel','Couteaux de DIO':'DIO Knives','Pierre rouge d’Aja':'Red Stone of Aja','Écharpe de Lisa Lisa':'Lisa Lisa Scarf','Armure du Berserker':'Berserker Armor','Dragon Slayer':'Dragon Slayer','Dague de salamandre':'Salamander Dagger','Épée des sylphes':'Sylph Sword','Hache des gnomes':'Gnome Axe','Balai de sorcière':'Witch Broom','Boussole de Nami':'Log Pose','Clima-Tact de Nami':'Clima-Tact','Bâton de Nami':'Clima-Tact','Perfect Clima-Tact':'Perfect Clima-Tact','Yoru de Mihawk':'Yoru','Kikoku de Law':'Kikoku','Murakumogiri de Newgate':'Murakumogiri','Ame no Habakiri':'Ame no Habakiri','Wadō Ichimonji':'Wado Ichimonji','Poneglyphe':'Poneglyph','Road Poneglyphe':'Road Poneglyph','Vivre card':'Vivre Card','Kairôseki':'Seastone','Escargophone noir':'Black Den Den Mushi','Buster Call Den Den Mushi':'Golden Den Den Mushi'}

def norm(s):return ' '.join(re.findall(r'[a-z0-9]+',''.join(c for c in unicodedata.normalize('NFKD',str(s).lower()) if not unicodedata.combining(c))))
ALIASES={norm(k):v for k,v in ALIASES.items()}
def slug(s):return hashlib.sha256(s.encode()).hexdigest()
def read(p,default):return json.loads(p.read_text(encoding='utf-8')) if p.exists() else default
def atomic(p,v):
 tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(v,encoding='utf-8');os.replace(tmp,p)
def dump(p,v):atomic(p,json.dumps(v,ensure_ascii=False,indent=2))
def safe_url(s):return isinstance(s,str) and urlparse(s).scheme=='https' and bool(urlparse(s).hostname) and not urlparse(s).username
def names(obj):return list(obj.values()) if isinstance(obj,dict) else [obj] if isinstance(obj,str) else []
def label(c):
 n=c['name']
 if c['id'] in HEROES:
  form=str(c.get('form','')).strip()
  if form:return n if norm(form) in ('base','source','reference','canon') else n+' '+form
  raw=c['id'].split(':',1)[1]
  prefix={'DB':'db','ONEPIECE':'onepiece','NARUTO':'naruto','HXH':'hxh','JOJO':'jojo','BERSERK':'berserk'}[c['universe']]
  slugname=norm(n).replace(' ','-')
  tail=raw.removeprefix(prefix+'-')
  tail=tail.removeprefix(slugname+'-') if tail.startswith(slugname+'-') else ''
  if tail not in ('','base','source','reference','canon'):return n+' '+tail.replace('-',' ')
  return n
 return ALIASES.get(norm(n),re.sub(r',\s*modèle\s*',', Model: ',n,flags=re.I))
def classify(c):
 if c['id'] in HEROES:return 'HERO_SOURCE_CANDIDATE'
 if c['category']=='relique':return 'ORIGINAL_RELIC_ART_REQUIRED'
 if c.get('sourceId','').startswith('fruit-'):return 'FRUIT_SOURCE'
 n=norm(c['name']);
 if c.get('sourceCanonStatus')=='EDITORIAL_PROPOSE' or re.search(r'\b(du relais|de l elan|du souffle|du rempart|du veilleur|de la riposte|du guetteur|de la route|des ombres)\b',n):return 'EDITORIAL_OBJECT_ART_REQUIRED'
 return 'WIKI_SOURCE_CANDIDATE'
def plan():
 groups={};rows=[]
 for id,c in CARDS.items():
  kind=classify(c);q=label(c);g=slug(c['universe']+'|'+kind+'|'+(id if id in HEROES else norm(q)))[:20];row={'id':id,'universe':c['universe'],'name':c['name'],'category':c.get('category','personnage'),'kind':kind,'query':q,'group':g,'existing_image':c.get('portrait') or OBJECTS.get(c['id'],{}).get('path','')};rows.append(row)
  if g not in groups:groups[g]={'group':g,'universe':c['universe'],'kind':kind,'query':q,'lookup':c['name'] if id in HEROES else q,'ids':[],'names':[]}
  groups[g]['ids'].append(id);groups[g]['names'].append(c['name'])
 dump(DATA/'source-queue.json',rows);dump(DATA/'source-groups.json',list(groups.values()))
 with (DATA/'source-queue.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';');w.writeheader();w.writerows(rows)
 originals=[{**r,'suggested_filename':r['group']+'.png','illustration_brief':f"Illustration originale de {r['name']} ({r['universe']}), objet central identifiable, sans texte ni cadre; ambiance et fonction cohérentes."} for r in rows if r['kind'].startswith(('EDITORIAL','ORIGINAL'))]
 dump(DATA/'original-art-queue.json',originals)
 if originals:
  with (DATA/'original-art-queue.csv').open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(originals[0]),delimiter=';');w.writeheader();w.writerows(originals)
 print('Queue',len(rows),'cards;',len(groups),'unique groups;',dict(Counter(r['kind'] for r in rows)));return list(groups.values())

def token_score(a,b):
 a,b=norm(a),norm(b)
 if not a or not b:return 0
 if a==b:return 1
 aa=set(a.split());bb=set(b.split());over=len(aa&bb)/max(1,len(aa|bb));ratio=difflib.SequenceMatcher(None,a,b).ratio()
 return .55*over+.45*ratio

def clean_candidate(g,c):
 if not safe_url(c.get('url')) or not safe_url(c.get('source_page')):return None
 c['candidate_id']=slug(g['group']+'|'+c['url'])[:24];c['group']=g['group'];c['ids']=g['ids'];c['query']=g['query'];c['license']=c.get('license') or 'UNKNOWN_REVIEW_REQUIRED';return c

class Client:
 def __init__(self,delay,refresh=False):
  import requests
  self.s=requests.Session();self.s.headers.update({'User-Agent':'KI-Arena local art review / 43 (metadata discovery; contact local project maintainer)'});self.delay=max(1.,delay);self.refresh=refresh;self.disabled=set();self.requests=0
 def get(self,url,params=None):
  p=CACHE/(slug(url+'|'+json.dumps(params or {},sort_keys=True))+'.json');host=urlparse(url).hostname
  if p.exists() and not self.refresh:return read(p,None)
  if host in self.disabled:raise RuntimeError('Source désactivée pour cette session (refus ou erreur réseau).')
  for attempt in range(2):
   try:
    time.sleep(self.delay);self.requests+=1;r=self.s.get(url,params=params,timeout=(8,20));
    if r.status_code in (401,403):self.disabled.add(host);raise RuntimeError('Accès refusé, source ignorée sans contournement')
    if r.status_code==429:
     retry=r.headers.get('Retry-After','5');time.sleep(min(60,int(retry) if retry.isdigit() else 5));continue
    r.raise_for_status();x=r.json()
    if isinstance(x,dict) and x.get('error'):raise RuntimeError(str(x['error'])[:200])
    dump(p,x);return x
   except Exception as e:
    if host in self.disabled:raise
    if attempt==1:self.disabled.add(host);raise RuntimeError(str(e)[:200])
  self.disabled.add(host);raise RuntimeError('Rate limit; retry in a later run')
 def wiki(self,url,**p):return self.get(url,{'action':'query','format':'json','formatversion':2,**p})

def op_bulk(cl,kind):
 rows=[];seen=set()
 for page in range(1,21):
  x=cl.get(OP+kind,{'page':page,'limit':100});a=x if isinstance(x,list) else x.get('data',x.get('results',[])) if isinstance(x,dict) else []
  if not a:break
  new=[v for v in a if v.get('id') not in seen];rows+=new;seen.update(v.get('id') for v in new)
  if not new:break
 return rows

def op_candidates(g,rows,kind):
 out=[]
 for v in rows:
  labels=names(v.get('name'));model=names(v.get('model'));alllabels=labels+[str(n)+', Model: '+str(m) for n in labels for m in model];sc=max((token_score(g['query'],n) for n in alllabels if n),default=0)
  # Never match a different Zoan model just because the base fruit name matches.
  if model and re.search(r'model',norm(g['query'])):
   sc=max((token_score(g['query'],str(n)+', Model: '+str(m)) for n in labels for m in model if n and m),default=0)
  if sc<.72:continue
  c=clean_candidate(g,{'title':next((x for x in alllabels if isinstance(x,str)),g['query']),'url':v.get('image_url'),'source_page':OP+kind+'/'+str(v['id']),'file_page':'','score':round(sc,3),'license':'UNKNOWN_REVIEW_REQUIRED','source_kind':'ONE_PIECE_API'})
  if c:out.append(c)
 return sorted(out,key=lambda a:-a['score'])[:3]

def wiki_batch(cl,api,gs):
 # 20 titles/query, exact redirects; imageinfo retrieves file-level provenance instead of image-search thumbnails.
 x=cl.wiki(api,titles='|'.join(dict.fromkeys(g.get('lookup',g['query']) for g in gs)),redirects=1,prop='info|images',inprop='url',imlimit=100)
 pages=x.get('query',{}).get('pages',[]);redirects={norm(a['from']):norm(a['to']) for a in x.get('query',{}).get('redirects',[])};want={}
 for g in gs:
  q=norm(g.get('lookup',g['query']));pp=[p for p in pages if not p.get('missing') and (norm(p.get('title'))==q or norm(p.get('title'))==redirects.get(q))];
  if not pp:continue
  p=pp[0];files=[]
  for f in p.get('images',[]):
   title=f.get('title','');n=norm(title);score=token_score(g['query'],re.sub(r'\.[^.]+$','',title.replace('File:','')))
   if re.search(r'\b(logo|icon|symbol|banner|avatar|stub|sprite|wiki|site|arrow|navigation)\b',n):continue
   if not re.search(r'\.(jpg|jpeg|png|webp)$',title,re.I):continue
   files.append((score,title))
  want[g['group']]=(p,sorted(files,key=lambda z:-z[0])[:5])
 ft=list(dict.fromkeys(t for p,ls in want.values() for _,t in ls));infos={}
 for i in range(0,len(ft),25):
  z=cl.wiki(api,titles='|'.join(ft[i:i+25]),prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=768)
  for p in z.get('query',{}).get('pages',[]):
   if p.get('imageinfo'):infos[p['title']]=p['imageinfo'][0]
 result={}
 for g in gs:
  if g['group'] not in want:continue
  p,ls=want[g['group']];out=[]
  for sc,t in ls:
   info=infos.get(t,{});meta=info.get('extmetadata',{});lic=meta.get('LicenseShortName',{}).get('value','');url=info.get('thumburl') or info.get('url')
   if min(info.get('width',0),info.get('height',0))<140:continue
   c=clean_candidate(g,{'title':t,'url':url,'source_page':p.get('fullurl',''),'file_page':info.get('descriptionurl',''),'score':round(sc,3),'license':html.unescape(re.sub('<[^>]+>','',lic)),'source_kind':'MEDIAWIKI','width':info.get('width'),'height':info.get('height')})
   if c:out.append(c)
  result[g['group']]=out[:3]
 return result

def wiki_search(cl,api,g):
 x=cl.wiki(api,list='search',srsearch=g['query'],srnamespace=0,srlimit=3)
 out=[]
 for a in x.get('query',{}).get('search',[]):
  t=a.get('title','');sc=token_score(t,g['query']);
  if sc<.62:continue
  ng={**g,'lookup':t};r=wiki_batch(cl,api,[ng]);
  for c in r.get(g['group'],[]):c['score']=round(.5*sc+.5*c['score'],3);c['query']=g['query'];out.append(c)
 return sorted(out,key=lambda c:-c['score'])[:3]


def discover(args,groups):
 cl=Client(args.delay,args.refresh);results=read(DATA/'candidates.json',{});errors={}
 selected=[g for g in groups if (args.world=='all' or g['universe']==args.world) and (args.refresh or not results.get(g['group'])) and (args.include_editorial or not g['kind'].startswith(('EDITORIAL','ORIGINAL')))][:args.limit]
 # One Piece bulk endpoints (documented array response, up to 100 per page).
 if any(g['universe']=='ONEPIECE' for g in selected):
  for kind in ('devil-fruits','weapons','characters'):
   pool=[g for g in selected if g['universe']=='ONEPIECE' and ((kind=='devil-fruits' and g['kind']=='FRUIT_SOURCE') or (kind=='weapons' and g['kind']=='WIKI_SOURCE_CANDIDATE') or (kind=='characters' and g['kind']=='HERO_SOURCE_CANDIDATE' and g['query']==g['lookup']))]
   if not pool:continue
   try:
    data=op_bulk(cl,kind)
    for g in pool:
     found=op_candidates(g,data,kind)
     if found:
      for x in found:x['match_status']='MANUAL_IDENTITY_AND_RIGHTS_REQUIRED'
      results[g['group']]=found
   except Exception as e:errors['ONEPIECE_API:'+kind]=str(e)
   dump(DATA/'candidates.json',results)
 # Catalog-wide direct title batches, including character pages; filename score uses exact form.
 for w,apis in WIKI.items():
  pending=[g for g in selected if g['universe']==w and not results.get(g['group'])]
  if not pending:continue
  # The same page can be relevant to several forms, but approvals remain independent.
  for api in apis:
   if not pending:break
   for i in range(0,len(pending),20):
    gs=pending[i:i+20]
    try:
     found=wiki_batch(cl,api,gs)
     for g in gs:
      for x in found.get(g['group'],[]):
       x['match_status']='MANUAL_IDENTITY_AND_RIGHTS_REQUIRED'
      if found.get(g['group']):results[g['group']]=found[g['group']]
     dump(DATA/'candidates.json',results)
    except Exception as e:errors[api]=str(e);break
   pending=[g for g in pending if not results.get(g['group'])]
  # Optional indexed search for groups without direct titles; do not loop on rejected hosts.
  if args.search_fallback:
   for g in pending:
    for api in apis:
     if urlparse(api).hostname in cl.disabled:continue
     try:
      found=wiki_search(cl,api,g)
      if found:
       for x in found:x['match_status']='MANUAL_IDENTITY_AND_RIGHTS_REQUIRED'
       results[g['group']]=found;break
     except Exception as e:errors[api]=str(e)
    dump(DATA/'candidates.json',results)
  print(w,'candidates',sum(bool(results.get(g['group'])) for g in selected if g['universe']==w),flush=True)
 dump(DATA/'discovery-errors.json',errors)
 print('HTTP calls',cl.requests,'candidate groups',sum(bool(v) for v in results.values()),flush=True)
 return results


def stage(args,groups):
 """Download one or more review thumbnails per group; never activate them automatically."""
 from PIL import Image,ImageOps
 import requests
 Image.MAX_IMAGE_PIXELS=40_000_000
 results=read(DATA/'candidates.json',{});dest=DATA/'previews';dest.mkdir(exist_ok=True)
 session=requests.Session();session.headers['User-Agent']='KI-Arena local art review / 44'
 errors={};disabled=set();count=0;last=0.
 selected=[g for g in groups if (args.world=='all' or g['universe']==args.world) and results.get(g['group'])][:args.limit]
 for g in selected:
  for c in results[g['group']][:args.previews_per_group]:
   try:
    url=c['url'];host=urlparse(url).hostname
    if not safe_url(url) or host in disabled:continue
    target=dest/(slug(url)[:32]+'.webp')
    if not target.exists():
     time.sleep(max(0,args.delay-(time.monotonic()-last)));last=time.monotonic()
     with session.get(url,timeout=(8,20),stream=True) as resp:
      if resp.status_code in (401,403,429):
       disabled.add(host);raise RuntimeError('Source refused/rate limited; skipped for this run')
      resp.raise_for_status()
      if not safe_url(resp.url) or not resp.headers.get('content-type','').startswith('image/'):raise ValueError('Not an image')
      buf=bytearray()
      for chunk in resp.iter_content(65536):
       buf.extend(chunk)
       if len(buf)>20*1024*1024:raise ValueError('Image too large')
     im=Image.open(io.BytesIO(buf));im.load();im=ImageOps.exif_transpose(im).convert('RGB')
     if min(im.size)<140:raise ValueError('Low resolution')
     c['pixel_size']=list(im.size)
     im.thumbnail((480,640),Image.Resampling.LANCZOS)
     target_tmp=target.with_suffix('.tmp');im.save(target_tmp,'WEBP',quality=84,method=4);os.replace(target_tmp,target)
     c['download_sha256']=hashlib.sha256(buf).hexdigest()
    c['preview']='previews/'+target.name;count+=1
   except Exception as e:errors[c['candidate_id']]=str(e)
  dump(DATA/'candidates.json',results)
 dump(DATA/'preview-report.json',{'staged':count,'errors':errors});print('Preview candidates staged',count,'errors',len(errors),flush=True)
 return count

def coverage(groups):
 results=read(DATA/'candidates.json',{});approved=read(DATA/'approved-map.json',{})
 rows=[]
 for g in groups:
  for id in g['ids']:
   c=CARDS[id]
   status='APPROVED' if id in approved else 'ORIGINAL_ART_REQUIRED' if g['kind'].startswith(('EDITORIAL','ORIGINAL')) else 'CANDIDATE_REVIEW' if results.get(g['group']) else 'PENDING_SEARCH_OR_NO_CANDIDATE'
   rows.append({'id':id,'universe':c['universe'],'name':c['name'],'query':g['query'],'status':status,'candidate_count':len(results.get(g['group'],[])),'old_image':c.get('portrait') or OBJECTS.get(c['id'],{}).get('path','')})
 with (DATA/'coverage.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';');w.writeheader();w.writerows(rows)
 print('Coverage:',dict(Counter(r['status'] for r in rows)))
 return rows

def review(groups):
 results=read(DATA/'candidates.json',{});records=[]
 for g in groups:
  for c in results.get(g['group'],[]):records.append({**c,'universe':g['universe'],'names':g['names']})
 payload=json.dumps(records,ensure_ascii=False).replace('<','\\u003c')
 template='''<!doctype html><meta charset="utf-8"><title>KI ARENA · Validation des sources</title><style>body{background:#151315;color:#eee9df;font:15px system-ui;margin:28px}h1{font-size:30px}a{color:#e5ba9d}input,button,select{background:#2b2528;color:#fff;border:1px solid #76635d;border-radius:6px;padding:8px}article{display:grid;grid-template-columns:150px 1fr;gap:14px;padding:14px;background:#231f22;border:1px solid #51474a;border-radius:10px;margin:12px 0}article img{width:150px;height:165px;object-fit:contain;background:#121212}small{color:#bdb2ab}label{display:block;margin:7px 0}header{position:sticky;top:0;background:#151315;padding:12px 0;z-index:2}button{cursor:pointer}#page{margin-left:10px}</style><h1>Contrôle des images V44</h1><p>Vérifier l'objet, sa version, sa provenance et le droit d'utilisation. Les images d'anime ne sont pas automatiquement libres. Les images distantes ne sont chargées qu'après clic. Exporter les approbations, puis lancer l'importateur.</p><header><input id="q" placeholder="Nom / univers"><button id="prev">Précédent</button><button id="next">Suivant</button><span id="page"></span> <button id="export">Exporter les approbations</button> <input type="file" id="restore" accept=".json"> <span id="count"></span></header><main id="items"></main><script>const rows=DATA_PAYLOAD;let approved={},page=0;const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));const count=()=>document.getElementById('count').textContent=Object.keys(approved).length+' approuvées';function render(){let q=document.getElementById('q').value.toLowerCase(),a=rows.filter(r=>(r.query+' '+r.universe+' '+r.names.join(' ')).toLowerCase().includes(q)),max=Math.max(0,Math.ceil(a.length/30)-1);page=Math.max(0,Math.min(page,max));document.getElementById('page').textContent=(page+1)+' / '+(max+1)+' · '+a.length+' candidats';document.getElementById('items').innerHTML=a.slice(page*30,page*30+30).map(r=>`<article data-cid="${esc(r.candidate_id)}"><div><img alt="Aperçu non chargé"><button class="load">Voir l’image</button></div><div><b>${esc(r.universe)} · ${esc(r.query)}</b><p>${esc(r.title)} <small>Score textuel ${r.score} · ${r.ids.length} carte(s)</small></p><p><a href="${esc(r.source_page)}" target="_blank" rel="noopener noreferrer">Source</a> ${r.file_page?`· <a href="${esc(r.file_page)}" target="_blank" rel="noopener noreferrer">Fiche fichier</a>`:''}</p><small>Licence déclarée : ${esc(r.license)}</small><label>Licence / justification vérifiée <input class="rights" placeholder="Licence ou permission et justificatif" value="${esc(approved[r.candidate_id]?.rights||'')}"></label><label>Nature de l’image <select class="kind"><option value="canonical_excerpt">Extrait / objet canonique vérifié</option><option value="editorial_illustration">Illustration éditoriale / fan art autorisé</option></select></label><label><input class="check" type="checkbox" ${approved[r.candidate_id]?'checked':''}> Identité vérifiée, droit d'utilisation confirmé</label><small>${esc(r.names.join(' · '))}</small></div></article>`).join('');for(const el of document.querySelectorAll('article')){const r=rows.find(x=>x.candidate_id===el.dataset.cid),ch=el.querySelector('.check'),rights=el.querySelector('.rights'),kind=el.querySelector('.kind');if(approved[r.candidate_id])kind.value=approved[r.candidate_id].kind;el.querySelector('.load').onclick=()=>{el.querySelector('img').src=r.preview||r.url};const save=()=>{if(ch.checked&&rights.value.trim()){for(const k in approved)if(approved[k].group===r.group&&k!==r.candidate_id)delete approved[k];approved[r.candidate_id]={...r,rights:rights.value.trim(),identity_verified:true,permission_verified:true,kind:kind.value}}else delete approved[r.candidate_id];count()};ch.onchange=()=>{if(ch.checked&&!rights.value.trim()){ch.checked=false;alert('Justification des droits nécessaire.')}save()};rights.onchange=save;kind.onchange=save}count()}document.getElementById('q').oninput=()=>{page=0;render()};document.getElementById('prev').onclick=()=>{page--;render()};document.getElementById('next').onclick=()=>{page++;render()};document.getElementById('export').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(Object.values(approved),null,2)],{type:'application/json'}));a.download='approvals-v44.json';a.click();URL.revokeObjectURL(a.href)};document.getElementById('restore').onchange=async e=>{try{for(const r of JSON.parse(await e.target.files[0].text()))approved[r.candidate_id]=r;render()}catch{alert('Fichier invalide')}};render()</script>'''
 atomic(DATA/'REVIEW_IMAGES.html',template.replace('DATA_PAYLOAD',payload));print('Review:',len(records),'candidates')

def apply(path):
 from PIL import Image,ImageOps
 import requests
 Image.MAX_IMAGE_PIXELS=40_000_000
 approved=read(path,[]);mapped=read(DATA/'approved-map.json',{});fail=[];done=0
 session=requests.Session();session.headers['User-Agent']='KI-Arena local art review / 44'
 imported=ROOT/'assets/v44/approved';imported.mkdir(exist_ok=True,parents=True)
 for a in approved:
  try:
   if a.get('identity_verified') is not True or a.get('permission_verified') is not True or not a.get('rights','').strip() or a.get('kind') not in ('canonical_excerpt','editorial_illustration'):raise ValueError('Identity and rights approval required')
   ids=a.get('ids',[])
   if not ids or not all(i in CARDS for i in ids):raise ValueError('Unknown card ID')
   if any(i in HEROES for i in ids) and len(ids)>1:raise ValueError('Hero forms require independent approval')
   url=a.get('url');local=a.get('local_path')
   if local:
    p=Path(local).expanduser().resolve()
    if p.stat().st_size>20*1024*1024:raise ValueError('Image too large')
    raw=p.read_bytes()
   elif safe_url(url) and safe_url(a.get('source_page')):
    p=CACHE/(slug(url)+'.image')
    if p.exists():raw=p.read_bytes()
    else:
     time.sleep(1.1)
     with session.get(url,timeout=(8,25),stream=True) as resp:
      resp.raise_for_status()
      if not safe_url(resp.url) or not resp.headers.get('content-type','').startswith('image/'):raise ValueError('Invalid image response')
      buf=bytearray()
      for chunk in resp.iter_content(65536):
       buf.extend(chunk)
       if len(buf)>20*1024*1024:raise ValueError('Image too large')
      raw=bytes(buf)
     p.write_bytes(raw)
   else:raise ValueError('Documented HTTPS source or local file required')
   im=Image.open(io.BytesIO(raw));im.load();im=ImageOps.exif_transpose(im).convert('RGB')
   if min(im.size)<140:raise ValueError('Insufficient resolution')
   im.thumbnail((768,960),Image.Resampling.LANCZOS)
   sha=hashlib.sha256(raw).hexdigest();p=imported/(sha[:32]+'.webp')
   if not p.exists():im.save(p,'WEBP',quality=88,method=4)
   for id in ids:
    mapped[id]={'path':p.relative_to(ROOT).as_posix(),'status':'SOURCE_APPROVED','source':a.get('source_page') or str(local),'file_page':a.get('file_page',''),'source_image':url,'license':a['rights'],'canonical_verified':a['kind']=='canonical_excerpt','kind':a['kind'],'sha256':sha};done+=1
  except Exception as e:fail.append({'ids':a.get('ids',[]),'error':str(e)})
 dump(DATA/'approved-map.json',mapped)
 atomic(ROOT/'src/v44/approved-art.js','export const APPROVED_ART='+json.dumps(mapped,ensure_ascii=False,separators=(',',':'))+';\n')
 duplicates=defaultdict(list)
 for id,record in mapped.items():duplicates[record.get('sha256','')].append(id)
 dump(DATA/'import-report.json',{'imported_card_mappings':done,'failures':fail,'same_content_review':[ids for sha,ids in duplicates.items() if sha and len(ids)>1]})
 print('Imported',done,'failures',len(fail));return fail

def main():
 p=argparse.ArgumentParser()
 p.add_argument('--include-editorial',action='store_true');p.add_argument('--stage',action='store_true');p.add_argument('--previews-per-group',type=int,choices=[1,2,3],default=1);p.add_argument('--plan',action='store_true');p.add_argument('--discover',action='store_true');p.add_argument('--review',action='store_true');p.add_argument('--apply',type=Path);p.add_argument('--world',choices=['all',*WIKI],default='all');p.add_argument('--limit',type=int,default=6000);p.add_argument('--delay',type=float,default=1.1);p.add_argument('--refresh',action='store_true');p.add_argument('--search-fallback',action='store_true')
 a=p.parse_args();groups=plan()
 if a.discover:discover(a,groups)
 if a.stage:stage(a,groups)
 if a.review or a.discover or a.stage:review(groups)
 failed=apply(a.apply) if a.apply else []
 coverage(groups)
 if a.discover and not any(read(DATA/'candidates.json',{}).values()):
  print('No candidate found. Check discovery-errors.json and your network.');raise SystemExit(3)
 if failed:raise SystemExit(2)
if __name__=='__main__':main()
