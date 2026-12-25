"""Cuts out the people: one picture for each body type, and the muscle map (front and back, with one tinted layer for each muscle).
python3 tools/art/people.py <folder with the sheets>"""
import os,sys
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from skimage.segmentation import watershed
SRC=sys.argv[1];OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','coach','body');os.makedirs(OUT,exist_ok=True)
TIF=np.array([10,186,178],np.float32)
def load(f):return Image.open(f'{SRC}/{f}.png').convert('RGB')
def alpha(im):
    """the ground is near black and the clothes only a little lighter, so only ground that touches the border is cut"""
    l=nd.gaussian_filter(np.asarray(im).astype(np.float32).mean(2),.6);g=float(np.median(l[:8]))
    lab,_=nd.label(l<g+7);e=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0};back=np.isin(lab,list(e))
    near=nd.binary_dilation(back,iterations=2)&~back;a=np.where(back,0,1.).astype(np.float32);a[near]=np.clip((l[near]-g-3)/34,.0,1);body=nd.label(a>.5)
    s=nd.sum(a>.5,body[0],range(body[1]+1));big=nd.binary_dilation(np.isin(body[0],np.where(s>4000)[0]),iterations=2);return a*big
def rgba(im,a):return Image.fromarray(np.dstack([np.asarray(im),(a*255).astype(np.uint8)]))
def save(im,n,q=84):im.save(f'{OUT}/{n}.webp','WEBP',quality=q,method=6)

# row by row, left to right. The keys are the ones in BODY in coach.js
TYPES={'men-15':('m','verythin slim slimsoft average soft over belly heavy veryheavy solid runner swimmer athletic classic builder'),
 'women-15':('f','verythin slim straight average hourglass pear apple curvy heavy veryheavy runner athletic strong power builder')}
def types():
    for f,(s,names) in TYPES.items():
        if not os.path.exists(f'{SRC}/{f}.png'):print('no',f);continue
        im=load(f);l=np.asarray(im.convert('L'));k=156/np.median(l[l>90]) # the same light on every sheet
        p=rgba(Image.fromarray(np.clip(np.asarray(im)*k,0,255).astype(np.uint8)),alpha(im));b=[x for x in nd.find_objects(nd.label(np.asarray(p)[...,3]>20)[0]) if x[0].stop-x[0].start>300];names=names.split()
        assert len(b)==len(names),len(b)
        b.sort(key=lambda x:x[0].stop);H=max(x[0].stop-x[0].start for x in b)+8;W=round(H*.47)
        for r in range(0,len(b),5):
            row=sorted(b[r:r+5],key=lambda x:x[1].start);base=max(x[0].stop for x in row)
            for x,k in zip(row,names[r:]):
                q=p.crop((x[1].start-1,base-H+4,x[1].stop+1,base+4));o=Image.new('RGBA',(W,H));o.paste(q,((W-q.width)//2,0));save(o,f'{s}-{k}')

MAP={('m','front'):('man',449.5,{
 'shoulders':[[(375,183),(345,190),(320,215),(314,245),(325,273),(332,263),(358,241),(372,222),(398,190),(385,186)]],
 'chest':[[(398,191),(425,192),(441,200),(447,220),(447,255),(440,270),(420,277),(400,279),(383,270),(370,252),(360,240),(378,215)]],
 'biceps':[[(358,245),(338,256),(325,285),(315,320),(318,338),(330,342),(345,332),(358,300),(363,265)]],
 'forearms':[[(308,320),(290,335),(270,380),(265,420),(250,455),(285,462),(303,430),(328,400),(342,365),(341,338),(318,352),(311,356)]],
 'abs':[[(412,282),(430,274),(448,274),(448,429),(428,428),(420,400),(417,350),(412,310)],[(380,278),(402,290),(409,345),(412,385),(417,426),(390,420),(374,414),(380,385),(379,325),(370,300)]],
 'back':[[(368,184),(420,158),(419,185),(390,184)]],
 'quads':[[(350,526),(420,535),(430,590),(428,635),(414,667),(402,648),(398,622),(393,612),(393,630),(383,643),(364,620),(350,570)]],
 'calves':[[(412,705),(420,750),(405,797),(398,770),(395,755),(400,725)],[(369,705),(350,745),(355,800),(362,860),(366,780),(366,730)]]}),
('m','back'):('man',1085.5,{
 'back':[[(1005,183),(1035,163),(1056,145),(1062,122),(1086,122),(1086,411),(1067,410),(1054,374),(1015,325),(1001,290),(997,242),(1015,232),(1030,210),(1034,200)]],
 'shoulders':[[(1004,184),(1033,199),(1025,212),(1010,228),(992,240),(968,250),(956,266),(950,240),(958,210),(980,190)]],
 'triceps':[[(992,243),(965,252),(948,280),(944,310),(950,340),(968,352),(985,325),(1000,290),(998,265)]],
 'forearms':[[(943,325),(922,350),(910,390),(898,440),(893,455),(922,460),(942,425),(968,395),(978,350),(955,360),(947,350)]],
 'glutes':[[(1003,452),(1040,438),(1085,446),(1085,525),(1050,541),(991,528)]],
 'hamstrings':[[(1022,540),(1082,536),(1066,610),(1058,680),(1048,700),(1043,640),(1040,622),(1010,680),(1013,650),(1005,610),(1008,570)]],
 'calves':[[(1018,688),(1003,700),(986,750),(990,790),(1007,803),(1022,775),(1026,770),(1035,795),(1042,803),(1055,775),(1055,740),(1046,700),(1040,693),(1030,715),(1026,710)]]}),
('f','front'):('woman',449.5,{
 'shoulders':[[(375,190),(350,196),(335,235),(338,270),(343,278),(355,258),(373,242),(385,222),(399,200),(395,192)]],
 'chest':[[(401,196),(440,197),(448,205),(448,290),(420,297),(390,290),(380,270),(380,250),(395,225)]],
 'biceps':[[(371,246),(350,260),(338,285),(332,320),(336,338),(345,341),(356,330),(370,295),(374,265)]],
 'forearms':[[(327,325),(308,340),(298,370),(288,405),(268,452),(294,462),(311,430),(338,400),(351,365),(356,338),(330,354)]],
 'abs':[[(420,308),(448,306),(448,437),(436,437),(427,400),(421,350)],[(386,309),(415,309),(419,350),(424,390),(432,436),(400,430),(378,417),(388,385),(395,350)]],
 'back':[[(394,188),(425,166),(427,188),(410,190)]],
 'quads':[[(353,506),(420,516),(433,590),(431,640),(419,662),(408,640),(404,618),(400,610),(399,625),(390,640),(374,628),(360,580),(352,540)]],
 'calves':[[(415,703),(422,750),(408,793),(402,760),(404,735)],[(376,705),(358,745),(364,800),(371,860),(372,780),(373,735)]]}),
('f','back'):('woman',1086,{
 'back':[[(1028,187),(1058,165),(1062,140),(1086,130),(1086,414),(1080,414),(1065,370),(1040,340),(1026,315),(1013,285),(1010,250),(1020,232),(1045,208),(1035,203)]],
 'shoulders':[[(1010,190),(1035,203),(1043,208),(1020,232),(1005,245),(985,260),(977,272),(972,240),(978,212),(993,195)]],
 'triceps':[[(1005,247),(985,263),(968,285),(963,320),(966,345),(985,352),(1000,325),(1014,290),(1010,265)]],
 'forearms':[[(960,330),(941,350),(928,395),(904,450),(932,460),(953,430),(981,395),(993,352),(970,362),(964,350)]],
 'glutes':[[(1003,452),(1040,438),(1086,446),(1086,515),(1050,530),(990,518)]],
 'hamstrings':[[(1024,528),(1082,526),(1075,570),(1066,620),(1060,680),(1054,690),(1048,640),(1045,620),(1018,678),(1022,650),(1011,600),(1012,565)]],
 'calves':[[(1025,685),(1010,700),(996,745),(1000,780),(1017,795),(1030,775),(1034,770),(1045,795),(1060,770),(1062,740),(1053,695),(1045,690),(1037,710),(1035,700)]]})}
def poly(size,p):m=Image.new('L',size);ImageDraw.Draw(m).polygon(p,fill=1);return np.asarray(m)>0
def solid(a,ax):
    """the crease in the shorts is as dark as the ground, so fill the shorts from side to side"""
    for y in range(430,526 if ax>800 else 512):
        x0=int(ax)-110;x=np.where(a[y,x0:x0+220]>.5)[0]+x0;a[y,x[0]:x[-1]+1]=1
def maps(only=None):
    for (s,side),(f,ax,mus) in MAP.items():
        if only and only!=f'{s}-{side}':continue
        im=load(f);a=alpha(im);solid(a,ax);arr=np.asarray(im).astype(np.float32);l=arr.mean(2);mk=np.zeros(l.shape,int);wide=np.zeros(l.shape,bool);names=list(mus)
        for i,n in enumerate(names):
            for p in mus[n]:
                for q in(p,[(2*ax-x,y) for x,y in p]):
                    m=poly(im.size,q);c=nd.binary_erosion(m,iterations=4);mk[c]=i+2;wide|=m
        mk[~nd.binary_dilation(wide,iterations=5)]=1
        w=watershed(255-nd.gaussian_filter(l,.7),mk);x0,x1,y0,y1=int(ax)-236,int(ax)+236,14,962
        save(rgba(im,a).crop((x0,y0,x1,y1)),f'{s}-{side}',86)
        for i,n in enumerate(names):
            r=np.any([poly(im.size,q) for p in mus[n] for q in(p,[(2*ax-x,y) for x,y in p])],0) if n=='glutes' else (w==i+2)&nd.binary_dilation(np.any([poly(im.size,q) for p in mus[n] for q in(p,[(2*ax-x,y) for x,y in p])],0),iterations=7)&((l>58)|(n=='chest')|(n=='back'))
            m=nd.gaussian_filter(r.astype(np.float32),.8)*a;cloth=np.clip((70-nd.uniform_filter(l,9))/30,0,1)
            v=np.where(cloth>0,(1-cloth)*(l/176)+cloth*(.62+l/110*.5),l/176);t=np.clip(TIF*np.clip(v,0,1.25)[...,None],0,255);
            save(Image.fromarray(np.dstack([t,m*255]).astype(np.uint8)).crop((x0,y0,x1,y1)),f'{s}-{side}-{n}',80)
if __name__=='__main__':
    a=sys.argv[2:]
    if not a or 'types' in a:types()
    if not a:maps()
    for x in a:
        if x!='types':maps(x) # such as f-back
