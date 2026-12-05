
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt
import subprocess, json, math, sys, hashlib
BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'assets/v50/audio'; OUT.mkdir(parents=True,exist_ok=True)
SR=22050
# Original procedural recordings. No third-party samples or compositions.
def times(d):return np.arange(int(d*SR))/SR
def sweep(t,f0,f1):return 2*np.pi*(f0*t+(f1-f0)*t*t/(2*max(t[-1],1/SR)))
def filt(x,low,high=None):
 return sosfilt(butter(2,[low,high] if high else low,btype='bandpass' if high else 'lowpass',fs=SR,output='sos'),x)
def tone(d,f0,f1=None,kind='sine',decay=4):
 t=times(d); ph=sweep(t,f0,f1 or f0)
 s={'sine':lambda:np.sin(ph),'metal':lambda:(np.sin(ph)+.45*np.sin(ph*2.71)+.3*np.sin(ph*4.18))*.6,'reed':lambda:(np.sin(ph)+.22*np.sin(ph*3)+.09*np.sin(ph*5))*.75,'buzz':lambda:np.tanh(2.6*np.sin(ph)),'bell':lambda:(np.sin(ph)+.4*np.sin(ph*2.01)+.27*np.sin(ph*3.79))*.65}[kind]()
 return s*np.minimum(1,t/.008)*np.exp(-decay*t/max(d,.01))*np.minimum(1,(d-t)/.025)
def noise(r,d,lo,hi,decay=4):
 t=times(d); x=filt(r.normal(0,1,len(t)),lo,hi);return x*np.minimum(1,t/.006)*np.exp(-decay*t/d)*np.minimum(1,(d-t)/.025)
def mix(dst,src,at=0,gain=1):
 i=int(at*SR); n=min(len(src),len(dst)-i)
 if n>0:dst[i:i+n]+=src[:n]*gain
def save(path,x,peak=.76):
 x=np.nan_to_num(x); x=x/max(.00001,np.max(np.abs(x)))*peak
 write(path,SR,(x*32767).astype(np.int16))
def recipe(f,v):
 r=np.random.default_rng(int(hashlib.sha256(f'{f}-{v}'.encode()).hexdigest()[:8],16)); det=1+(v-1)*.075
 x=np.zeros(int(SR*1.65))
 def T(d,a,b=None,k='sine',at=0,g=1,dec=4):mix(x,tone(d,a*det,(b or a)*det,k,dec),at,g)
 def N(d,a,b,at=0,g=1,dec=4):mix(x,noise(r,d,a,b,dec),at,g)
 def chime(notes,at=0,step=.11,kind='bell',g=.38):
  for i,n in enumerate(notes):T(.52,n,k=kind,at=at+i*step,g=g,dec=3)
 if f=='punch':N(.10,120,2400,g=.9);T(.17,135,45,g=.8);N(.18,800,4000,g=.25)
 elif f=='kick':N(.3,900,5200,g=.7,dec=2);T(.2,175,65,at=.25,g=.72);N(.12,140,1700,.24,.8)
 elif f=='uppercut':T(.23,210,630,'reed',g=.38,dec=2);N(.12,250,4600,.2,.9);T(.35,165,42,at=.24,g=.65)
 elif f=='rush':N(.39,700,7800,g=.68,dec=1.5);T(.22,630,170,'reed',.12,.4);N(.16,140,3000,.32,.9);T(.25,135,47,at=.32,g=.6)
 elif f=='sweep':N(.30,220,2200,g=.62,dec=2);N(.15,650,5100,.2,.65);T(.31,100,34,at=.23,g=.75)
 elif f=='heavy':N(.18,250,1800,g=.5);T(.48,100,26,'buzz',.22,.7);N(.65,35,230,.22,1,2);N(.22,1200,4800,.24,.55)
 elif f=='slash':N(.26,1600,7600,g=1,dec=2);T(.28,980,240,'metal',.12,.4)
 elif f=='projectile':N(.035,800,9800,g=1);T(.18,1900,380,'reed',.02,.5);N(.11,250,3200,.35,.85)
 elif f=='beam':T(.38,105,780,'buzz',g=.4,dec=1);T(.50,390,95,'buzz',.32,.42,1.8);N(.57,600,4900,.29,.45,1.7);T(.24,140,38,at=.72,g=.8)
 elif f=='multi':
  for i in range(3):N(.09,160,3200,i*.09,.7);T(.13,170+i*42,65,at=i*.09,g=.55)
 elif f=='blast':T(.30,220,70,'buzz',g=.55);N(.75,35,1000,.25,1.1,2.1);T(.5,74,25,at=.25,g=.65)
 elif f=='critical':N(.12,1500,9000,.24,1);T(.4,120,36,'buzz',.24,.8);chime([1100,1650],.28,.05,g=.38)
 elif f=='counter':T(.16,690,1210,'metal',g=.6);N(.13,300,4100,.25,.9);T(.25,180,48,at=.26,g=.65)
 elif f=='heal':chime([440,554,659,880],0,.13,'bell');N(.6,2500,5800,g=.13,dec=2)
 elif f=='shield':T(.53,530,155,'metal',g=.6,dec=2);chime([330,495,660],.1,.035,'bell',.25)
 elif f=='buff':chime([196,294,392,587],0,.09,'reed',.35);T(.5,98,196,'buzz',g=.15)
 elif f=='control':T(.6,380,125,'reed',g=.7,dec=2);N(.32,500,1400,.22,.35)
 elif f=='dot':N(.30,100,1800,g=.45);T(.24,93,67,'buzz',g=.34)
 elif f=='aura':T(.8,65,180,'buzz',g=.4,dec=1.5);chime([220,330,440,660],.25,.12,'bell',.3);N(.75,200,1700,.12,.4,1.8)
 elif f=='revive':chime([262,392,523,659,784,1046],0,.12,'bell',.34);T(.75,131,262,'reed',.18,.18)
 elif f=='ko':T(.65,155,28,'metal',g=.6,dec=2);N(.65,50,650,.16,.75,2);N(.4,1600,3000,.38,.1)
 elif f=='low':
  for i in range(2):T(.15,62,43,at=i*.30,g=.8);T(.10,95,55,at=i*.30+.10,g=.4)
 elif f=='weapon':chime([740,1110,1480],0,.06,'metal',.5);N(.2,2000,7200,g=.2)
 elif f=='combat':T(.6,65,42,'buzz',g=.65);N(.35,80,480,.02,.7);chime([220,330,440],.25,.13,'metal',.45)
 elif f=='boss':T(1.3,45,34,'buzz',g=.65,dec=1.8);T(.8,110,57,'metal',.12,.45);N(1.1,40,400,.12,.8,1.7)
 elif f=='fire':N(.8,150,6300,g=.85,dec=1.5);T(.45,75,36,'buzz',.2,.35);N(.18,2800,8000,.26,.4)
 elif f=='poison':
  for i in range(6):T(.16,260+i*49,80+i*16,'sine',i*.085,.36);N(.08,200,1400,i*.085,.24)
 elif f=='bleed':N(.18,1200,5300,g=.8);T(.25,240,73,'reed',.16,.5);N(.3,240,900,.28,.35)
 elif f=='freeze':chime([1800,1400,2100,2600],0,.065,'bell',.26);N(.43,3500,10000,g=.55,dec=2)
 elif f=='chain':
  for i in range(5):T(.2,530+i*79,210,'metal',i*.095,.55);N(.07,1700,8000,i*.095,.5)
 elif f=='gravity':T(.9,110,33,'buzz',g=.8,dec=1.8);N(.7,60,800,.15,.65,2);T(.45,230,60,'metal',.27,.23)
 elif f=='silence':T(.32,600,110,'bell',g=.6);N(.12,800,4300,.16,.4);T(.42,72,72,at=.23,g=.4)
 elif f=='mark':chime([890,890,1335],0,.12,'sine',.5);T(.2,175,95,at=.3,g=.35)
 elif f=='fracture':
  for i in range(5):N(.15,1800,10000,i*.045,.5);T(.24,1400+i*190,440,'metal',i*.045,.3)
 elif f=='drain':T(.8,430,95,'reed',g=.7,dec=1.8);N(.6,200,1900,.12,.32,2);chime([150,225,300],.35,.1,'sine',.35)
 elif f=='cleanse':N(.65,2200,9000,g=.3,dec=1.8);chime([523,659,784,1046,1318],0,.075,'bell',.3)
 elif f=='haste':N(.32,1000,7000,g=.6,dec=2);T(.44,220,1380,'reed',g=.6,dec=2);T(.15,1300,620,at=.35,g=.26)
 elif f=='dodge':N(.28,1800,7500,g=.85,dec=2.5);T(.20,860,320,'reed',g=.25)
 elif f=='lightning':
  for i in range(5):N(.07,1000,10000,i*.08,.8);T(.1,1350+i*120,80,'buzz',i*.08,.26)
  N(.55,50,300,.32,.6,2)
 elif f=='vortex':T(.85,150,420,'buzz',g=.36,dec=1.5);N(.8,180,2800,g=.65,dec=1.5);T(.35,480,63,'reed',.43,.5)
 elif f=='summon':chime([220,277,392,554],0,.1,'reed',.4)
 elif f=='time':
  for i in range(7):T(.08,920 if i%2 else 620,k='metal',at=i*.11,g=.46)
  T(.6,130,130,'reed',.38,.22)
 elif f=='execute':N(.3,1000,8000,g=.65);T(.6,105,30,'buzz',.25,.8);N(.2,200,4500,.3,.85)
 elif f=='transfer':chime([330,440,550,660],0,.1,'sine',.46);T(.45,740,330,'metal',.32,.2)
 elif f=='team':chime([196,247,294,392,494],0,.065,'reed',.35);T(.6,98,147,'reed',g=.4)
 elif f=='stealth':N(.65,250,2500,g=.55,dec=1.9);T(.62,580,105,'sine',g=.38)
 elif f=='icebreak':
  for i in range(8):T(.18,1300+r.uniform(0,2300),530,'bell',i*.035,.35);N(.07,2500,10000,i*.035,.3)
 elif f=='eclipse':T(1.1,58,43,'buzz',g=.65,dec=1.5);T(.85,290,95,'reed',g=.4,dec=2);N(.7,110,1100,.22,.45,2)
 elif f=='ricochet':
  for i in range(3):T(.22,1800-i*350,460,'metal',i*.17,.6);N(.08,1300,6500,i*.17,.5)
 elif f=='water':N(.85,180,2600,g=.85,dec=1.7);T(.4,250,90,'sine',.25,.4);N(.35,600,4500,.42,.55)
 elif f=='wind':N(.75,700,7800,g=.85,dec=1.6);T(.6,440,160,'reed',g=.27)
 elif f=='earth':N(.8,35,240,g=.95,dec=1.8);T(.5,92,28,'buzz',.14,.6);N(.35,300,1800,.28,.7)
 elif f=='metal':T(.7,270,120,'metal',g=.85,dec=2);N(.19,1600,8500,.10,.65);T(.35,170,47,.0 if False else 'sine',.15,.5)
 elif f=='spirit':chime([330,495,740,990],0,.13,'bell',.35);T(.95,165,330,'reed',g=.25,dec=2)
 elif f=='thread':
  for i in range(5):T(.22,1300+i*130,260,'reed',i*.07,.45);N(.12,2200,8300,i*.07,.3)
 # trim meaningful silence, but keep a minimum for delayed samples
 idx=np.where(np.abs(x)>.0009)[0]; end=min(len(x),max(int(.15*SR),(idx[-1]+int(.035*SR)) if len(idx) else len(x)))
 return x[:end]
profiles=json.loads((BASE/'src/v50/profiles.js').read_text().split('export const PROFILES=')[1].split(';\n')[0])
for f in profiles:
 for v in range(3):save(OUT/f'{f}-{v}.wav',recipe(f,v),.75)
# Scores: 12 original 8/16-bar instrumental loops with different motifs, meters, timbres and percussion.
scenes={
 'menu':(84,[0,3,7,10,5,8,7,2],[0,7,12,10,7,3,5,2],'bell','reed',False),
 'map':(96,[0,5,3,7,0,8,5,7],[0,2,7,9,12,9,7,2],'reed','bell',False),
 'rest':(66,[0,5,7,3,0,8,5,7],[12,7,3,7,10,7,5,2],'bell','sine',False),
 'event':(90,[0,1,5,3,0,8,6,1],[0,1,5,7,8,7,5,1],'reed','bell',False),
 'combat0':(148,[0,0,3,5,0,0,8,7],[0,12,7,15,12,7,10,3],'buzz','metal',True),
 'combat1':(118,[0,2,5,0,7,5,3,2],[0,2,5,7,9,7,5,2],'reed','metal',True),
 'combat2':(132,[0,5,7,3,0,5,10,7],[12,7,5,7,10,12,15,10],'reed','bell',True),
 'combat3':(156,[0,6,3,9,0,7,3,6],[0,6,12,15,18,12,9,6],'buzz','bell',True),
 'combat4':(112,[0,8,5,7,0,3,10,7],[7,10,12,15,12,10,7,3],'metal','bell',True),
 'combat5':(140,[0,1,0,6,0,3,1,7],[0,1,12,6,7,6,3,1],'buzz','reed',True),
 'boss':(162,[0,1,6,0,3,8,6,1],[0,12,13,6,18,15,13,7],'buzz','metal',True),
 'victory':(108,[0,5,7,0,9,5,7,0],[0,4,7,12,16,12,7,12],'bell','reed',False),
 'defeat':(62,[0,3,8,5,0,1,5,0],[12,10,8,7,3,2,1,0],'reed','sine',False)}
def score(name,data):
 bpm,ch,mel,lead,pad,drums=data;beat=60/bpm; bars=8; L=int(SR*beat*4*bars);x=np.zeros(L);r=np.random.default_rng(sum(map(ord,name)))
 root=110 if name not in ('boss','combat5') else 82.41
 def put(s,pos,g):
  i=int(pos*SR)%L
  n=min(len(s),L-i);x[i:i+n]+=s[:n]*g
  if len(s)>n:x[:min(L,len(s)-n)]+=s[n:n+min(L,len(s)-n)]*g
 for bar in range(bars):
  f=root*2**(ch[bar]/12); off=bar*4*beat
  for note in [0,3 if name!='victory' else 4,7]:
   put(tone(beat*3.9,f*2**(note/12),kind=pad,decay=1.4),off,.045)
  for b in range(4):
   pos=off+b*beat
   if drums:
    put(tone(.18,100,35,decay=5),pos,.32 if b%2==0 else .19)
    if b%2:put(noise(r,.15,600,6500,5),pos,.19)
    for k in range(2 if name!='combat3' else 4):put(noise(r,.045,4000,9900,6),pos+k*beat/(2 if name!='combat3' else 4),.065)
   put(tone(beat*.8,f*.5,kind='reed' if not drums else 'buzz',decay=2.2),pos,.18)
   if (bar+b)%3 or drums:
    n=mel[(bar*3+b)%8]; fq=root*2**(n/12)*2
    put(tone(beat*.85,fq,kind=lead,decay=2.8),pos,.12)
   if drums and (b+bar)%2:put(tone(beat*.36,f*2,kind=pad,decay=3),pos+beat*.5,.1)
 # periodic seamless boundaries by short fade for click prevention
 edge=int(.035*SR);x[:edge]*=np.linspace(0,1,edge);x[-edge:]*=np.linspace(1,0,edge)
 return x
def ogg(name,x):
 temp=OUT/(name+'.wav');save(temp,x,.68);dest=OUT/(name+'.ogg')
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(temp),'-c:a','libvorbis','-q:a','4',str(dest)],check=True);temp.unlink()
for name,data in scenes.items():ogg('music-'+name,score(name,data))
# 6 longer non-musical ambiance loops. Distinct filters and micro-events.
for i in range(6):
 r=np.random.default_rng(501+i);d=14;t=times(d);w=r.normal(0,1,len(t));x=np.zeros(len(t))
 if i==0:x=filt(w,180,1000)*(.38+.24*np.sin(2*np.pi*t/7));mix(x,tone(.23,1900,2400),4.3,.14);mix(x,tone(.19,2300,1600),10.2,.12)
 elif i==1:x=filt(w,80,420)*(.6+.3*np.sin(2*np.pi*t/7));x+=filt(w,1000,2400)*.09
 elif i==2:x=filt(w,450,6200)*.46;x+=filt(w,70,260)*.25
 elif i==3:x=filt(w,110,480)*.18; x+=np.sin(2*np.pi*73*t)*.025;mix(x,tone(2.5,310,370,'bell',1.8),2.6,.15);mix(x,tone(1.6,440,330,'bell',2),9,.12)
 elif i==4:x=filt(w,120,2000)*.23
 elif i==5:x=filt(w,400,4800)*.3;mix(x,noise(r,3.8,25,180,2),5,.85)
 if i==4:
  for at in r.uniform(0,13.8,55):mix(x,noise(r,.035,900,7300,5),at,.5)
 edge=int(.12*SR);x[:edge]*=np.linspace(0,1,edge);x[-edge:]*=np.linspace(1,0,edge)
 ogg(f'ambience-{i}',x)
print('Audio files:',len(list(OUT.iterdir())))
