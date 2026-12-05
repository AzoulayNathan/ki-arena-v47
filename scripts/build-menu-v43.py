#!/usr/bin/env python3
"""Text-free mode artwork, composed from local world art and selected character portraits."""
from PIL import Image,ImageOps,ImageDraw,ImageFilter,ImageEnhance
from pathlib import Path
import math,json,random
R=Path(__file__).resolve().parents[1]; O=R/'assets/v43/modes';O.mkdir(exist_ok=True,parents=True);S=Image.Resampling.LANCZOS
HERO={'DB':'assets/v36/hero-goku-approved.png','HXH':'assets/v28/portraits/killua-godspeed.webp','NARUTO':'assets/v40/portraits/form-naruto-naruto-uzumaki-mode-ermite.webp','ONEPIECE':'assets/v27/portraits/luffy-gear5.webp','JOJO':'assets/v27/portraits/jotaro-star-platinum.webp','BERSERK':'assets/v27/portraits/guts-berserker-armor.webp'}
RIVAL={'DB':'assets/v30/portraits/db-vegeta-super-saiyan-2.webp','HXH':'assets/v40/portraits/form-hxh-gon-freecss-transformation-adulte.webp','NARUTO':'assets/v28/portraits/sasuke-rinnegan.webp','ONEPIECE':'assets/v40/portraits/ONEPIECE_roronoa-zoro.webp','JOJO':'assets/v40/portraits/JOJO_dio.webp','BERSERK':'assets/v27/portraits/griffith-hawk.webp'}
EXTRAS={'DB': ['assets/v40/portraits/DB_piccolo.webp', 'assets/v40/portraits/form-db-freezer-premiere-forme.webp', 'assets/v40/portraits/DB_trunks.webp', 'assets/v40/portraits/form-db-cell-imparfait.webp'], 'ONEPIECE': ['assets/v40/portraits/ONEPIECE_nami.webp', 'assets/v40/portraits/ONEPIECE_sanji.webp', 'assets/v40/portraits/ONEPIECE_nico-robin.webp', 'assets/v40/portraits/ONEPIECE_usopp.webp'], 'NARUTO': ['assets/v40/portraits/NARUTO_sakura-haruno.webp', 'assets/v40/portraits/NARUTO_kakashi-hatake.webp', 'assets/v40/portraits/NARUTO_gaara.webp', 'assets/v40/portraits/NARUTO_itachi-uchiha.webp', 'assets/v40/portraits/NARUTO_rock-lee.webp'], 'HXH': ['assets/v40/portraits/HXH_kurapika.webp', 'assets/v40/portraits/HXH_leorio-paradinight.webp', 'assets/v40/portraits/HXH_hisoka-morow.webp', 'assets/v40/portraits/HXH_chrollo-lucilfer.webp', 'assets/v40/portraits/HXH_biscuit-krueger.webp'], 'JOJO': ['assets/v40/portraits/JOJO_joseph-joestar.webp', 'assets/v40/portraits/JOJO_josuke-higashikata.webp', 'assets/v40/portraits/JOJO_giorno-giovanna.webp', 'assets/v25/reviewed/so-01.webp', 'assets/v40/portraits/JOJO_jean-pierre-polnareff.webp'], 'BERSERK': ['assets/v40/portraits/BERSERK_casca.webp', 'assets/v40/portraits/BERSERK_schierke.webp', 'assets/v40/portraits/BERSERK_farnese.webp', 'assets/v40/portraits/BERSERK_serpico.webp', 'assets/v40/portraits/BERSERK_zodd.webp']}
MODES=['solo','draft','auto5','tournament','auction','cup','keep','preferences','duel','rank','pairs','intruder','relay']
A={'DB':(235,152,75),'HXH':(92,191,145),'NARUTO':(230,112,64),'ONEPIECE':(75,177,221),'JOJO':(173,112,215),'BERSERK':(188,63,79)}
W,H=720,420

def bg(path):return ImageOps.fit(Image.open(R/path).convert('RGB'),(W,H),method=S).convert('RGBA')
def panel(path,size,accent,angle=0,card=False):
 a=ImageOps.fit(Image.open(R/path).convert('RGB'),size,method=S,centering=(.5,.30)).convert('RGBA');m=Image.new('L',a.size);d=ImageDraw.Draw(m);d.rounded_rectangle((0,0,size[0]-1,size[1]-1),radius=12,fill=255);a.putalpha(m)
 if card:ImageDraw.Draw(a).rounded_rectangle((1,1,size[0]-2,size[1]-2),radius=12,outline=accent,width=3)
 return a.rotate(angle,Image.Resampling.BICUBIC,expand=True) if angle else a

def paste(im,a,x,y):
 shadow=Image.new('RGBA',im.size);s=Image.new('RGBA',a.size,(0,0,0,255));s.putalpha(a.getchannel('A'));shadow.alpha_composite(s,(x+7,y+9));im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(14)));im.alpha_composite(a,(x,y))

def soft(im,path,side):
 a=ImageOps.fit(Image.open(R/path).convert('RGB'),(400,H),method=S,centering=(.5,.22)).convert('RGBA');m=Image.new('L',a.size);d=ImageDraw.Draw(m)
 for x in range(400):
  f=(x/400 if side=='right' else (399-x)/400);d.line((x,0,x,H),fill=min(255,int(f*600)))
 a.putalpha(m);im.alpha_composite(a,(W-400 if side=='right' else 0,0))
manifest={}
for w,hero in HERO.items():
 scene=f'assets/v33/univers/fonds/{w}_fond.webp';rival=RIVAL[w];accent=A[w];extra=EXTRAS[w];roster=[hero,rival]+extra
 worlddir=R/'assets/v43/worlds';worlddir.mkdir(exist_ok=True)
 im=ImageEnhance.Brightness(bg(scene).convert('RGB')).enhance(.76).convert('RGBA');soft(im,hero,'right');file=f'assets/v43/worlds/{w}.webp';im.convert('RGB').save(R/file,'WEBP',quality=84,method=4);manifest[f'{w}:world']={'path':file,'sources':[scene,hero],'status':'LOCAL_EDITORIAL_COMPOSITION'}
 for mode in MODES:
  source=scene
  if mode in ('tournament','cup'):source='assets/v16/tournament-gates.webp' if mode=='tournament' else 'assets/v33/solo/acts/act-05-citadelle-celeste.webp'
  if mode=='auction':source='assets/v13/auction.webp'
  if mode=='draft' and w not in ('JOJO','BERSERK'):source=f'assets/v33/draft/{w}_recrutement.webp'
  im=ImageEnhance.Brightness(bg(source).convert('RGB')).enhance(.50).convert('RGBA');d=ImageDraw.Draw(im,'RGBA')
  if mode=='solo':soft(im,hero,'right')
  elif mode in ('auto5','duel','preferences','cup'):
   soft(im,hero,'left');soft(im,rival,'right');d=ImageDraw.Draw(im);d.line((W//2+45,0,W//2-45,H),fill=accent+(205,),width=3)
   if mode in ('auto5','cup'):
    for i,p in enumerate([hero,rival,extra[0]] if mode=='auto5' else [rival,extra[1],hero]):paste(im,panel(p,(90,128),accent,angle=(i-1)*9,card=True),210+78*i,252)
  elif mode in ('draft','rank','pairs','intruder','relay','keep','auction'):
   if mode=='draft':spec=[(extra[0],95,85,-18),(hero,255,42,0),(extra[1],410,85,18)]
   elif mode=='rank':spec=[(roster[i],48+i*122,115-i*15,0) for i in range(5)]
   elif mode=='pairs':spec=[(roster[[0,2,1,1,0,2][i]],140+(i%3)*145,20+(i//3)*195,0) for i in range(6)]
   elif mode=='intruder':spec=[(roster[i],50+i*160,70+(i%2)*35,(i-1)*4) for i in range(4)]
   elif mode=='relay':spec=[(roster[i],75+i*155,85+i*12,-8+i*5) for i in range(4)]
   elif mode=='keep':spec=[(hero,155,50,-7),(rival,385,75,12)]
   else:spec=[(hero,235,48,-10),(rival,390,90,10)]
   size=(170,245) if len(spec)<=3 else (112,165) if len(spec)>=5 else (145,205)
   for p,x,y,angle in spec:paste(im,panel(p,size,accent,angle,True),x,y)
   if mode=='auction':
    d=ImageDraw.Draw(im); # simple coin stack, not a third-party image
    for k in range(5):
     x=95+(k%2)*24;y=310-k*12;d.ellipse((x,y,x+72,y+23),fill=(160,111,55),outline=(255,209,127),width=2)
   if mode=='relay':
    d=ImageDraw.Draw(im)
    for x in [220,375,530]:d.line((x,330,x+40,330),fill=accent,width=3);d.polygon([(x+40,330),(x+31,324),(x+31,336)],fill=accent)
  else: # tournament, hero with entrance gate
   soft(im,hero,'right');d=ImageDraw.Draw(im);d.arc((110,90,390,370),200,340,fill=accent,width=3)
  # restrained cinematic vignette; no burnt-in label
  overlay=Image.new('RGBA',(W,H));dr=ImageDraw.Draw(overlay)
  for y in range(H):dr.line((0,y,W,y),fill=(8,8,11,int(max(0,(y/H-.65))*145)))
  im.alpha_composite(overlay);file=f'assets/v43/modes/{w}-{mode}.webp';im.convert('RGB').save(R/file,'WEBP',quality=84,method=4);manifest[f'{w}:{mode}']={'path':file,'sources':[source,hero,rival,*extra],'status':'LOCAL_EDITORIAL_COMPOSITION'}
(R/'data/REPORTS_V43/menu-art.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2));print('Mode images',len(manifest))
