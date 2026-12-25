"""Makes every picture the app uses: python3 make.py [name ...]. A strip holds 12 frames side by side, which the app plays back and forth."""
import sys,os,numpy as np
from PIL import Image
from rig import Renderer,lerp,HERE
from moves import M,H,E
OUT=os.path.join(HERE,'..','..','coach');os.makedirs(OUT,exist_ok=True);N=12;R=Renderer();want=set(sys.argv[1:])
def strip(name,fn,w,h,view,q=80):
    im=Image.new('RGBA',(w*N,h))
    for i in range(N):im.paste(Image.fromarray(R.frame(fn(i/(N-1)),w,h,2,**view)),(i*w,0))
    im.save(f'{OUT}/{name}.webp',quality=q,method=6,alpha_quality=85)
BARE={'pull-up','push-up','crunch','hip-raise','air-bike','plank','side-plank','dumbbell-curl','bench-press','superman','cable-crossover','lateral-raise','glute-bridge'}   # shown without the tank top
ease=lambda t:(1-np.cos(np.pi*t))/2
def arcs(m,bare=1):
    def f(t):
        s=ease(t);p=lerp(m['a'],m['b'],s)
        for k,h in m['arc'].items():x=p[k];p[k]=(x[0],x[1]+h*np.sin(np.pi*s),x[2])
        return {**p,'shirt':bare}
    return f
for k,m in M.items():
    if not want or k in want:
        strip(k,arcs(m,k not in BARE),480,420,{'lw':1.3,**m['view']});os.makedirs(OUT+'/t',exist_ok=True)
        Image.fromarray(R.frame(arcs(m,k not in BARE)(.7),192,168,3,**{**m['view'],'dist':m['view']['dist']*.9})).save(f'{OUT}/t/{k}.webp',quality=82,method=6)
bl=lambda i:.08 if i==7 else 1
side=dict(hr=(-.25,.97,.10),er=(-1,0,-.5))
def talk(t):i=round(t*11);s=np.sin(t*np.pi*2);return dict(mouth=[.1,.7,.3,.9,.2,.6,.1,.8,.4,.9,.3,.1][i],blink=bl(i),head=(2*s,4*s,3*np.sin(t*np.pi)),hl=(.44,1.16+.05*s,.34),el=(.7,-1,-.3),ol=1,**side)
def hi(t):a=np.sin(t*np.pi*2);return dict(mouth=.75,blink=bl(round(t*11)),head=(0,0,-5),tor=(0,0,-2),hl=(.58+.09*a,1.68,.12),el=(1,-.5,0),ol=1,**side)
def think(t):s=ease(t);return dict(blink=bl(round(t*11)),smile=.4,look=(1,1.4),head=(-5,-8,7+3*s),hl=(.09,1.36+.012*s,.23),el=(.7,-1,.2),hr=(-.02,1.06,.24),er=(-1,-.5,0))
def cheer(t):s=ease(t);return dict(pel=(0,.88+.10*s,0),mouth=.9,blink=1,smile=1.3,**H(.52,1.72+.12*s,.05),**E(1,-.3,0),fl=(.15,.075+.07*s,0),fr=(-.15,.075+.07*s,0))
def flex(t):s=ease(t);return dict(shirt=0,blink=bl(round(t*11)),mouth=0,smile=1.3,**H(.46-.05*s,1.58+.02*s,.06),**E(1,-.35-.1*s,0),head=(0,10*s-5,0),tor=(-3*s,0,0))
for n,f in dict(talk=talk,hi=hi,think=think,cheer=cheer,flex=flex).items():
    if not want or n in want:strip('me-'+n,f,440,550,dict(az=14,el=4,ta=(0,1.17,0),dist=4.9,lw=1.9),84)
