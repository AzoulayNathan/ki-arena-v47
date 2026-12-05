#!/usr/bin/env python3
"""Offline editorial artwork from existing raster atlases; NOT canonical image sourcing."""
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFilter
import hashlib,json,math,random,re,unicodedata,colorsys
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data/REPORTS_V43'; OUT=ROOT/'assets/v43/objects'; OUT.mkdir(parents=True,exist_ok=True)
CAT=json.loads((DATA/'catalog-input.json').read_text()); W,H=360,480
WORLDS={'DB':(239,158,64),'ONEPIECE':(65,174,207),'NARUTO':(221,92,55),'HXH':(83,190,126),'JOJO':(173,104,219),'BERSERK':(151,61,63)}
RES=Image.Resampling.LANCZOS
LOCAL={
'DB:db-consommable-haricot-senzu':(0,.10,1,.82),
'DB:db-arme-casque-lame-de-chi-chi':(0,.06,1,.82),
'DB:db-armure-armure-de-combat-saiyan':(0,.07,1,.82),
'ONEPIECE:onepiece-arme-clima-tact':(0,.08,1,.80),
'ONEPIECE:onepiece-arme-clima-tact-de-nami':(0,.08,1,.80),
'NARUTO:naruto-arme-samehada':(0,.23,1,.83),
'NARUTO:naruto-arme-kusanagi-item':(0,0,1,1),
'NARUTO:naruto-arme-epee-de-kusanagi':(0,0,1,1),
}
legacy={p.stem:p for p in (ROOT/'assets/equipment').rglob('*.webp')}
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if not unicodedata.combining(c))
def rng_for(s):return random.Random(int(hashlib.sha256(s.encode()).hexdigest()[:16],16))
def slug(s):return hashlib.sha256(s.encode()).hexdigest()[:24]
ATLAS={'weapon':'assets/v25/weapons-atlas.webp','object':'assets/v25/objects-atlas.webp'}; SPRITES={}
for typ,path in ATLAS.items():
 im=Image.open(ROOT/path).convert('RGB'); a=im.width/4;b=im.height/4
 for i in range(16):
  x=i%4;y=i//4;crop=im.crop((round(x*a)+5,round(y*b)+5,round((x+1)*a)-5,round((y+1)*b)-5)).resize((320,320),RES)
  arr=np.asarray(crop,dtype=np.float32);bg=np.array([247,236,219]); diff=np.sqrt(np.sum((arr-bg)**2,axis=2));alpha=np.clip((diff-15)/48,0,1)
  # Keep interiors of objects opaque, remove cream connected to the outside.
  from collections import deque
  allowed=alpha<.8;seen=np.zeros((320,320),dtype=bool);q=deque()
  for k in range(320):
   for yy,xx in ((0,k),(319,k),(k,0),(k,319)):
    if allowed[yy,xx] and not seen[yy,xx]:seen[yy,xx]=True;q.append((yy,xx))
  while q:
   yy,xx=q.popleft()
   for ny,nx in ((yy-1,xx),(yy+1,xx),(yy,xx-1),(yy,xx+1)):
    if 0<=ny<320 and 0<=nx<320 and allowed[ny,nx] and not seen[ny,nx]:seen[ny,nx]=True;q.append((ny,nx))
  aa=np.where(seen,alpha,1);spr=Image.fromarray(np.dstack([arr.astype('uint8'),(aa*255).astype('uint8')]),'RGBA');SPRITES[(typ,i)]=spr.crop(spr.getbbox())
def choose(h):
 n=norm(h['name']);c=h['category'];op=h.get('params',{}).get('op','');has=lambda p:re.search(p,n) is not None
 if c=='relique':return ('object',{'ward':7,'cover':4,'bastion':7,'aid':14,'mend':14,'chorus':11,'purify':15,'sacrifice':11,'rupture':15,'burn':15,'expose':9,'weaken':10,'rally':11,'haste':8,'provoke':7,'retaliate':5,'leech':14,'silence':10,'echo':11,'transfer':8,'inspire':15,'slow':8,'mark':9,'pierce':15,'drain':14}.get(op,15))
 if c=='arme':
  if has(r'\barc\b|fronde|kabuto(?!wari)'):return ('object',3)
  for p,i in [(r'arbalete',13),(r'fusil|canon|blaster|lance.roquette|mitraillette',12),(r'pistolet|revolver',11),(r'kunai|shuriken|etoile|senbon|aiguille',10),(r'yo.yo|toupie',9),(r'ballon|balle',8),(r'eventail|basho.sen|gunbai',15),(r'canne|parapluie',14),(r'baton|calumet|clima.tact|flute|tonfa',1),(r'marteau|masse|gourdin|kabutowari',3),(r'hache|fauchon',4),(r'dague|couteau|lames|ciseaux|griffe|kiba',5),(r'\blance\b|javelot|hallebarde|epieu|trident|bisento|nuibari',2),(r'katana|kusanagi|shusui|kitetsu|enma|raiu|shigure|yubashiri|ichimonji|habakiri',6),(r'sabre|gryphon|napoleon|soto muso',7)]:
   if has(p):return ('weapon',i)
  return ('weapon',0)
 if c=='armure':return ('object',7 if has(r'bouclier|garde|carapace') else 5 if has(r'gants|bracelet|brassard|manchette|bottes|gantelet|epauliere') else 6 if has(r'cape|robe|kimono|manteau|veste|echarpe|tunique|uniforme|vetement|tenue') else 4)
 if c=='consommable':return ('object',12 if has(r'senzu|haricot|ration|repas|pilule|fruit|graine') else 13 if has(r'kit|batterie|trousse|bandage|capsule|charge') else 14)
 return ('object',8 if has(r'boussole|carte|log.pose|sextant|horloge') else 9 if has(r'radar|scouter|detecteur|scanner|lentille|miroir|antenne|intercom') else 10 if has(r'livre|carnet|grimoire|parchemin|sceau|contrat|carte|permis|licence|journal') else 11 if has(r'chaine|collier|bague|anneau|bracelet|insigne|corde|cle|sifflet') else 13 if has(r'kit|trousse|sac|boite') else 15)
Y,X=np.mgrid[0:H,0:W];XX=X/W;YY=Y/H;BASE={}
for world,col in WORLDS.items():
 im=ImageOps.fit(Image.open(ROOT/f'assets/v33/univers/fonds/{world}_fond.webp').convert('RGB'),(W,H),method=RES).filter(ImageFilter.GaussianBlur(6));BASE[world]=np.asarray(im,dtype=np.float32)
def stage(h,r):
 col=np.array(WORLDS[h['universe']],dtype=float);base=BASE[h['universe']];cx=r.uniform(.30,.70);cy=r.uniform(.32,.44);light=np.exp(-((XX-cx)**2+(YY-cy)**2)*8);vign=np.clip(1-((XX-.5)**2+(YY-.46)**2)*1.3,0,1)
 arr=(base*.43+col[None,None,:]*light[:,:,None]*.20+np.array([8,10,14]))*vign[:,:,None];im=Image.fromarray(np.clip(arr,0,255).astype('uint8'),'RGB').convert('RGBA');d=ImageDraw.Draw(im,'RGBA')
 for _ in range(13):
  px=r.randrange(W);py=r.randrange(30,415);rad=r.choice([1,1,2,3]);d.ellipse((px-rad,py-rad,px+rad,py+rad),fill=(*tuple(map(int,col)),r.randint(35,110)))
 return im

def fruit(h,r):
 # Original conceptual fruit render, explicitly NOT canonical. Sculptural varied shapes.
 n=norm(h['name']);palette={'mera':(222,69,31),'goro':(238,197,47),'yami':(91,51,155),'hie':(82,185,225),'ope':(208,38,77),'hana':(214,105,159),'gomu':(115,82,196)};rgb=tuple(round(v*255) for v in colorsys.hsv_to_rgb(r.random(),.56,.82))
 for k,v in palette.items():
  if n.startswith(k):rgb=v;break
 size=300;yy,xx=np.mgrid[0:size,0:size];xx=(xx-150)/112;yy=(yy-160)/105;theta=np.arctan2(yy,xx);shape=1+r.uniform(.035,.13)*np.cos(theta*r.choice([3,5,6,8])+r.random()*4);radius=np.sqrt((xx*r.uniform(.88,1.1))**2+(yy*r.uniform(.88,1.15))**2);mask=radius<shape;z=np.sqrt(np.maximum(0,1-(radius/shape)**2));shade=np.clip(.37+.64*z-.23*xx-.15*yy,.22,1.35);gloss=np.exp(-((xx+.40)**2+(yy+.43)**2)*10)*.32;arr=np.zeros((size,size,4),dtype=np.uint8);arr[:,:,:3]=np.clip(np.array(rgb)[None,None,:]*shade[:,:,None]+255*gloss[:,:,None],0,255);arr[:,:,3]=mask*255;im=Image.fromarray(arr,'RGBA');lines=Image.new('RGBA',im.size);d=ImageDraw.Draw(lines);dark=tuple(int(c*.48) for c in rgb)+(220,)
 for y in range(75,255,37):
  for x in range(60+(y%3)*7,255,41):
   if not mask[y,x]:continue
   rad=r.uniform(12,21);rot=r.random()*6.28;pts=[]
   for t in range(35):
    a=t/34*math.pi*2.15+rot;rr=rad*(1-t/40);pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr*.74))
   d.line(pts,fill=dark,width=2)
 lines.putalpha(Image.fromarray(np.minimum(np.asarray(lines.getchannel('A')),arr[:,:,3])));im.alpha_composite(lines);d=ImageDraw.Draw(im);d.line([(150,66),(154,40),(178,21),(194,32),(187,44),(178,37)],fill=(50,90,42,255),width=10,joint='curve');d.line([(150,66),(154,40),(178,21),(194,32),(187,44),(178,37)],fill=(125,166,78,255),width=3,joint='curve');return im.crop(im.getbbox())

def place_sprite(im,s,r,secondary=False):
 s=s.copy();cap=round((130 if secondary else 292)*r.uniform(.89,1.03));s.thumbnail((cap,cap),RES);s=s.rotate(r.uniform(-15,15),resample=Image.Resampling.BICUBIC,expand=True);x=(W-s.width)//2+r.randint(-12,12)+(80 if secondary else 0);y=(H-s.height)//2-38+r.randint(-16,16)+(65 if secondary else 0);sh=Image.new('RGBA',im.size);shadow=Image.new('RGBA',s.size,(0,0,0,0));shadow.putalpha(s.getchannel('A').point(lambda a:int(a*.76)));sh.alpha_composite(shadow,(x+4,y+12));im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(13)));im.alpha_composite(s,(x,y))
manifest={};rows=[]
previous={r["id"]:r for r in json.loads((DATA/"object-art.json").read_text())} if (DATA/"object-art.json").exists() else {}
for j,h in enumerate(CAT['items']+CAT['relics']):
 ident=h['id'];
 if previous.get(ident,{}).get('status')=='SOURCE_APPROVED':
  rec=previous[ident];rows.append(rec);manifest[ident]={k:v for k,v in rec.items() if k not in ('id','universe','name','category')};continue
 r=rng_for(ident);file=f'assets/v43/objects/{slug(ident)}.webp';p=ROOT/file;im=stage(h,r);ref=LOCAL.get(ident)
 if ref and h.get('sourceId') in legacy:
  old=legacy[h['sourceId']];a=Image.open(old).convert('RGB');w,hh=a.size;a=a.crop(tuple(round(x*y) for x,y in zip(ref,(w,hh,w,hh))));im=ImageOps.fit(a,(W,H),method=RES,centering=(.5,.4)).convert('RGBA');status='LOCAL_SUBJECT_REVIEWED';source=str(old.relative_to(ROOT));kind='local_excerpt'
 elif h.get('sourceId','').startswith('fruit-'):
  place_sprite(im,fruit(h,r),r);status='EDITORIAL_FRUIT_NOT_CANON';source='procedural conceptual fruit; no external source';kind='original_concept'
 else:
  typ,i=choose(h);s=SPRITES[(typ,i)]
  if h['category']=='relique':place_sprite(im,SPRITES[('object',11 if i!=11 else 15)],r,True)
  place_sprite(im,s,r);status='EDITORIAL_ATLAS_COMPOSITION';source=f'{ATLAS[typ]}#cell={i}; assets/v33/univers/fonds/{h["universe"]}_fond.webp';kind='shared_illustration_source'
 im.convert('RGB').save(p,'WEBP',quality=84,method=3)
 rec={'path':file,'status':status,'source':source,'kind':kind,'license':'UNKNOWN_EXISTING_ASSET' if kind!='original_concept' else 'ORIGINAL_CONCEPT_CODE','canonical_verified':False};manifest[ident]=rec;rows.append({'id':ident,'universe':h['universe'],'name':h['name'],'category':h['category'],**rec})
 if (j+1)%200==0:print(j+1,flush=True)
(DATA/'object-art.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));(ROOT/'src/v43/object-art.js').write_text('/* Generated per-ID image index; statuses distinguish editorial from sourced art. */\nexport const OBJECT_ART='+json.dumps(manifest,ensure_ascii=False,separators=(',',':'))+';\n')
print('Images',len(rows))
