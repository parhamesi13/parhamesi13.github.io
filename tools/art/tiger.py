"""Cuts the tiger out of the picture sheets and writes the pictures the app shows.
python3 tools/art/tiger.py <folder with the sheets>   (poses.png, exercise-1.png, ...). Name sheets after the folder to do only those"""
import os,sys
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
SRC=sys.argv[1];OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','coach')
UP=2

def cut(im,steel=()):
    """RGB sheet on flat light gray to RGBA. The tiger has black outlines, so every edge is black mixed with gray"""
    im=im.resize((im.width*UP,im.height*UP),Image.LANCZOS);a=np.asarray(im).astype(np.float32)
    bg=np.median(np.concatenate([a[:9].reshape(-1,3),a[-9:].reshape(-1,3)]),0);l=a.mean(2)
    flat=(np.abs(a-bg).max(2)<16)&(a.max(2)-a.min(2)<9)
    lab,n=nd.label(flat);size=nd.sum(flat,lab,range(n+1));edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))
    # see-through gaps are flat; steel bars, plate hubs and teeth are as light, but small or shaded
    sd=nd.standard_deviation(l,lab,range(n+1));mid=nd.mean(l,lab,range(n+1))-bg.mean()
    def gap(i,b):
        h,w=b[0].stop-b[0].start,b[1].stop-b[1].start;bar=h<=10*UP and w>=2.5*h;slit=h>=1.8*w
        return not bar and size[i]>(20 if slit else 48)*UP*UP and sd[i]<7.2 and abs(mid[i])<7
    keep=np.array([False]+[i in edge or bool(gap(i,b)) for i,b in enumerate(nd.find_objects(lab),1)])
    for x,y in steel:keep[lab[y*UP,x*UP]]=False
    back=keep[lab]
    near=nd.binary_dilation(back,iterations=2*UP+1)&~back
    al=np.ones(l.shape,np.float32);al[back]=0
    al[near]=np.clip((bg.mean()-l[near]-6)/(bg.mean()-46),0,1)
    out=np.where(near[...,None],np.clip((a-(1-al[...,None])*bg)/np.maximum(al[...,None],.05),0,255),a);out[al==0]=0
    return np.dstack([out,al*255]).astype(np.uint8)

def suit(im,seeds):
    """an orange strip of fur at the waist, where the suit should be closed, becomes suit"""
    a=np.asarray(im).copy();w=a.astype(int);lab,_=nd.label((w[...,0]>55)&(w[...,0]-w[...,2]>25)) # its shaded end is brown
    for x,y in seeds:
        assert lab[y,x] and (lab==lab[y,x]).sum()<1500,(x,y)
        m=nd.binary_dilation(lab==lab[y,x],iterations=3);a[m]=np.minimum(a[m][:,:1],[44,40,40])
    return Image.fromarray(a)
def rub(im,shapes):
    """paints background over a part that should not be there"""
    for p in shapes:
        m=Image.new('L',(im.width*4,im.height*4));ImageDraw.Draw(m).polygon([(x*4,y*4) for x,y in p],fill=255)
        im.paste(im.getpixel((4,4)),(0,0),m.resize(im.size,Image.BOX))
    return im
def cell(r,i,rows=2,cols=3):
    h,w=r.shape[0]//rows,r.shape[1]//cols;y,x=divmod(i,cols);y,x=y*h,x*w
    lab,n=nd.label(r[...,3]>0);box=nd.find_objects(lab);m=np.zeros(n+1,bool)
    for k,b in enumerate(box):
        cy,cx=(b[0].start+b[0].stop)/2,(b[1].start+b[1].stop)/2;m[k+1]=y<=cy<y+h and x<=cx<x+w and (b[0].stop-b[0].start)*(b[1].stop-b[1].start)>400
    q=r.copy();q[~m[lab]]=0;return q
def box(q):
    ys,xs=np.where(q[...,3]>8);return xs.min(),ys.min(),xs.max()+1,ys.max()+1
def save(im,name,q=88):
    im.save(os.path.join(OUT,name),'WEBP',quality=q,method=6,alpha_quality=95)

def main():
    if not sys.argv[2:]:
        p=cut(Image.open(SRC+'/poses.png').convert('RGB'))
        for i,n in{0:'talk',1:'hi',2:'point',3:'flex',4:'think',5:'cheer'}.items():
            q=cell(p,i);x0,y0,x1,y1=box(q);g=Image.fromarray(q[y0:y1,x0:x1])
            W,H=640,960;k=min(1,(W-8)/g.width,(H-8)/g.height)
            g=g.resize((round(g.width*k),round(g.height*k)),Image.LANCZOS);c=Image.new('RGBA',(W,H));c.alpha_composite(g,((W-g.width)//2,H-g.height-4));save(c,f'me-{n}.webp')
    for sheet,names in SHEETS.items():
        if sys.argv[2:] and sheet not in sys.argv[2:]:continue
        r=cut(suit(rub(Image.open(f'{SRC}/{sheet}.png').convert('RGB'),RUB.get(sheet,())),STRIP.get(sheet,())),STEEL.get(sheet,()))
        for c,n in enumerate(names):
            if not n:continue
            k=len(names);fr=[np.pad(cell(r,i,2,k),((0,150*UP),(0,0),(0,0))) for i in(c,c+k)]
            if n in MOVE:fr[1]=np.roll(fr[1],MOVE[n]*UP,1)
            b=[box(f) for f in fr];x0=min(v[0] for v in b);x1=max(v[2] for v in b);base=[v[3] for v in b];d=DROP.get(n,0)*UP;base[d<0]+=abs(d);top=max(base[k]-b[k][1] for k in(0,1))
            F=(640,560);k=min((F[0]-24)/(x1-x0),(F[1]-24)/top,1);s=Image.new('RGBA',(F[0]*2,F[1]))
            for j,f in enumerate(fr):
                g=Image.fromarray(f[max(0,base[j]-top):base[j],x0:x1]);g=g.resize((round(g.width*k),round(g.height*k)),Image.LANCZOS);s.alpha_composite(g,(j*F[0]+(F[0]-g.width)//2,F[1]-12-g.height))
            save(s,f'{n}.webp');save(s.crop((F[0],0,2*F[0],F[1])).resize((192,168),Image.LANCZOS),f't/{n}.webp');print(n)
# top row start, bottom row end
SHEETS={'exercise-1':['barbell-squat','dumbbell-curl','dumbbell-shoulder-press'],
 'sheet-1':['barbell-deadlift','romanian-deadlift','barbell-row'],
 'sheet-2':['dumbbell-squat','dumbbell-lunge','dumbbell-rear-lunge'],
 'sheet-3':['bodyweight-squat','bodyweight-lunge','step-up'],
 'sheet-4':['dumbbell-deadlift','one-arm-row',None],
 'sheet-5':['barbell-calf-raise','dumbbell-calf-raise','bodyweight-calf-raise'],
 'sheet-6':['overhead-press','barbell-curl','hammer-curl'],
 'sheet-7':['lateral-raise','overhead-triceps-extension','bench-dip'],
 'sheet-8':['bench-press','dumbbell-bench-press','incline-dumbbell-press'],
 'sheet-9':['push-up','close-push-up','feet-elevated-push-up'],
 'sheet-10':['lat-pulldown','seated-cable-row','pull-up'],
 'sheet-11':['triceps-pushdown','cable-crossover','leg-extension'],
 'sheet-12':['leg-curl','glute-bridge','hip-raise'],
 'sheet-13':['crunch',None,'superman'],
 'sheet-14':['plank','side-plank'],
 'sheet-15':['rear-delt-fly','air-bike']} # None: that picture is not used
STRIP={'sheet-1':[(1224,228),(712,740)],'sheet-4':[(721,218),(216,725)],
 'sheet-9':[(271,295),(734,301),(1287,272),(1280,768),(277,778)],
 'sheet-12':[(256,267),(256,745)],'sheet-14':[(416,310),(428,765)]}
RUB={'sheet-7':[[(678.5,656),(682.5,664),(688,673.5),(695.6,681.3),(697,687.5),(698,693),(690,697),(660,697),(660,652)]]} # a second half of the dumbbell behind the arm
DROP={'bench-dip':32,'feet-elevated-push-up':5,'lat-pulldown':3,'leg-extension':-4,'pull-up':-118} # how much lower the end picture sits (higher when negative), so the bench or the bar stays in place
STEEL={'sheet-10':[(377,150),(377,660)],'sheet-4':[(665,752)]} # a plate hub as flat as the background
# sheet pixels to the right, so the box or the toes stay in place
MOVE={'push-up':8,'step-up':60,'barbell-calf-raise':12,'dumbbell-calf-raise':17,'bodyweight-calf-raise':11}
if __name__=='__main__':main()
