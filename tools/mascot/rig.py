"""The mascot's skeleton. A pose is a dict of a few body positions; two-bone IK finds the elbows and knees."""
import numpy as np, subprocess, os
HERE=os.path.dirname(os.path.abspath(__file__))
v=lambda *a:np.array(a,float)
def unit(a):return a/max(np.linalg.norm(a),1e-9)
def rot(pitch=0,yaw=0,roll=0):
    p,y,r=np.radians([pitch,yaw,roll]);c,s=np.cos,np.sin
    X=np.array([[1,0,0],[0,c(p),-s(p)],[0,s(p),c(p)]]);Y=np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]]);Z=np.array([[c(r),-s(r),0],[s(r),c(r),0],[0,0,1]])
    return Y@Z@X            # columns are the local x (its left), y (up the spine), z (front)
def ik(a,t,l1,l2,pole):
    d=t-a;L=np.linalg.norm(d);m=(l1+l2)*.9995
    if L>m:t=a+d/L*m;d=t-a;L=m
    L=max(L,abs(l1-l2)+1e-3);u=d/np.linalg.norm(d);x=(l1*l1-l2*l2+L*L)/(2*L);h=np.sqrt(max(l1*l1-x*x,0));n=pole-u*pole.dot(u)
    return a+u*x+unit(n)*h,t
UA,FA,TH,SH=.285,.275,.402,.402
# body shape: shoulder, chest, muscle, arm, leg, waist, hip as multipliers; belly and bust are 0 to 1
BODY=dict(sh=1,ch=1,mu=1,arm=1,leg=1,wa=1,hip=1,belly=0,bust=0,abs=1,glute=0)
STAND=dict(pel=(0,.90,0),hip=(0,0,0),tor=(0,0,0),head=(0,0,0),hl=(.36,.86,.05),hr=(-.36,.86,.05),el=(.5,0,-1),er=(-.5,0,-1),fl=(.13,.075,0),fr=(-.13,.075,0),kl=(.12,0,1),kr=(-.12,0,1),pl=0,pr=0,yl=12,yr=-12,blink=1,mouth=0,look=(0,0),smile=1,props=[],ol=0,o_r=0)
def lerp(a,b,t):
    o={}
    for k in {**a,**b}:
        x,y=a.get(k,STAND.get(k)),b.get(k,STAND.get(k))
        if k=='props':o[k]=[(p[0],)+tuple(tuple(np.array(m,float)*(1-t)+np.array(n,float)*t) if isinstance(m,(tuple,list,np.ndarray)) else (m if isinstance(m,(int,str)) else m*(1-t)+n*t) for m,n in zip(p[1:],q[1:])) for p,q in zip(x,y)]
        elif isinstance(x,(tuple,list)):o[k]=tuple(np.array(x,float)*(1-t)+np.array(y,float)*t)
        else:o[k]=x*(1-t)+y*t
    return o
I=np.eye(3)
def build(pose):
    q={**STAND,**pose};S=[]
    def add(t,g,m,k,a,b=(0,0,0),R=I,r1=0,r2=0):S.append((t,g,m,k,*a,*b,*R[:,0],*R[:,1],*R[:,2],r1,r2))
    ell=lambda g,m,k,c,r,R=I:add(0,g,m,k,c,r,R);cone=lambda g,m,k,a,b,r1,r2:add(1,g,m,k,a,b,I,r1,r2)
    B={**BODY,**q.get('body',{})};mu,am,lm,wa,hi,fe=B['mu'],B['arm'],B['leg'],B['wa'],B['hip'],B['bust']>0
    P=v(*q['pel']);Rp=rot(*q['hip']);Rc=rot(*q['tor'])
    waist=P+Rp@v(0,.10,0);C=waist+unit(Rp@v(0,1,0)*.4+Rc@v(0,1,0)*.6)*.09+Rc@v(0,.17,0)
    c=lambda x,y,z:C+Rc@v(x,y,z);p=lambda x,y,z:P+Rp@v(x,y,z)
    # torso: broad V shape
    ell(0,0,.05,p(0,.02,0),(.150*hi,.12,.112*max(hi,.95)),Rp);cone(0,0,.07,p(0,.05,0),c(0,-.10,0),.128*wa,.135*(wa+B['ch'])/2)
    if B['belly']:b_=B['belly'];ell(0,0,.09,p(0,.13,.045+.055*b_),(.150+.055*b_,.135+.03*b_,.105+.060*b_),Rp@rot(4,0,0))
    if B['glute']:
        for s in(1,-1):ell(0,0,.04,p(.078*s,-.045,-.070),(.095,.100,.085*B['glute']),Rp)
    k_=B['ch'];ell(0,0,.07,c(0,.01,-.012),(.222*k_,.190,.138*(.5+.5*k_)),Rc)
    for s in(1,-1):
        if not fe:ell(0,0,.028+.03*(1-min(mu,1)),c(.088*s*k_,.045,.082*(.6+.4*k_)),(.100*k_,.080,.062*(.45+.55*mu)),Rc@rot(0,18*s,-10*s))
        ell(0,0,.06,c(.150*s*k_,-.03,-.03),(.070*(.5+.5*mu),.150,.080*(.6+.4*mu)),Rc@rot(0,0,-14*s));cone(0,0,.06,c(.05*s,.185,-.02),c(.175*s*B['sh'],.13,-.015),.068*(.6+.4*mu),.070*(.6+.4*mu))
        if B['abs']>0:
            for i in range(3):ell(0,0,.020,c(.040*s,-.095-.060*i,.098*(.35+.65*wa)-.004*i+.006*B['abs']),(.036,.027,.012*B['abs']),Rc)
    # the head is a plain ball that floats a little above the body, like the dot in the Bitewise mark
    Rh=Rc@rot(*q['head']);nk=c(0,.20,0);hr=(.174,.174,.174);HC=nk+Rh@v(0,.226,.016)
    cone(0,0,.06,c(0,.12,-.01),c(0,.185,-.004),.092,.066);ell(13,0,0,HC,hr,Rh)
    # arms
    hands={}
    for s,h,e,n in((1,'hl','el','l'),(-1,'hr','er','r')):
        T=v(*q[h]);sh=c(.243*s*B['sh'],.105,-.01);up=unit(T-sh);sh=sh+Rc@v(0,.035,0)*max(0,up.dot(Rc@v(0,1,0)));E,H=ik(sh,T,UA,FA,v(*q[e]));hands[n]=H
        ell(0,0,.05,sh+unit(E-sh)*.015,tuple(.101*(.45*am+.55*mu) for _ in range(3)));cone(0,0,.035,sh,E,.074*am,.056*am);d=unit(E-sh);f=unit(H-E);bend=unit(f-d*f.dot(d)) if abs(f.dot(d))<.9995 else Rc@v(0,0,1);R=np.stack([unit(np.cross(d,bend)),d,bend],1)
        fl=(1-f.dot(d))/2;ell(0,0,.05,sh+(E-sh)*.52+bend*(.022+.014*fl)*mu,(.055*(am+mu)/2,.090,(.052+.012*fl)*(am+mu)/2),R);ell(0,0,.05,sh+(E-sh)*.48-bend*.024*mu,(.056*(am+mu)/2,.096,.048*(am+mu)/2),R)
        cone(0,0,.05,E,H,.057*am,.038*(.5+.5*am));ell(0,0,.05,E+(H-E)*.28,(.064*(am+mu)/2,.088,.058*(am+mu)/2),np.stack([unit(np.cross(f,bend+v(1e-4,0,0))),f,unit(np.cross(unit(np.cross(f,bend+v(1e-4,0,0))),f))],1))
        op=q['ol'] if s>0 else q['o_r'];hc=H+f*.030;ell(0,0,.018,hc,(.056,.060,.049),R if fl>.02 else Rc);th=Rc@v(-s,0,0)
        if op>.5:
            for j in(-1,0,1,):cone(0,0,.012,hc+f*.02+th*.026*j,hc+f*(.098-.010*abs(j))+th*.052*j,.021,.018)
            cone(0,0,.012,hc+th*.02,hc+f*.030+th*.080,.020,.017);continue
        cone(0,0,.016,hc+bend*.034+th*-.022,hc+bend*.040+th*.020,.019,.018)
    # legs, shorts and shoes
    for s,ft,kn,pt,yw in((1,'fl','kl','pl','yl'),(-1,'fr','kr','pr','yr')):
        hp=p(.088*s*(.5+.5*hi),-.035,0);K,A=ik(hp,v(*q[ft]),TH,SH,v(*q[kn]));d=unit(K-hp);f=unit(A-K);b=d-f*d.dot(f);b=unit(b) if np.linalg.norm(b)>.02 else unit(v(*q[kn]))
        R=np.stack([unit(np.cross(d,b)),d,unit(np.cross(unit(np.cross(d,b)),d))],1)
        cone(0,0,.05,hp,K,.108*lm,.069*(.4+.6*lm));ell(0,0,.07,hp+(K-hp)*.55+b*.022*mu,(.076*(lm+mu)/2,.130,.064*(lm+mu)/2),R);cone(0,0,.06,K,A,.066*(.4+.6*lm),.042*(.6+.4*lm))
        R2=np.stack([unit(np.cross(f,b)),f,unit(np.cross(unit(np.cross(f,b)),f))],1);ell(0,0,.06,K+(A-K)*.32-b*.024*mu,(.064*(lm+mu)/2,.115,.060*(lm+mu)/2),R2)
        cut=.36 if fe else .50;cone(1,1,.04,hp,hp+(K-hp)*(cut-.18),.122*lm+.006,.120*lm+.004);add(5,1,1,.03,hp+(K-hp)*.12,hp+(K-hp)*cut,I,.120*lm,(.112 if fe else .124)*lm)
        F=rot(q[pt],q[yw],0) if not np.ndim(q[pt]) else rot(*q[pt]);an=A
        ell(0,0,.035,an+F@v(0,-.036,.050),(.052,.036,.108),F);ell(0,0,.03,an+F@v(0,-.022,-.004),(.046,.046,.052),F)
    b_=B['belly'];hx,hz=.190*hi+.01*b_,.156*max(hi,.95)+.045*b_;add(4,1,1,.04,p(0,-.01,.02*b_),(hx,.185,hz),Rp,-.03,.115)
    if B['glute']:
        for s in(1,-1):ell(1,1,.05,p(.078*s,-.045,-.070),(.107,.110,.097*B['glute']),Rp)
    if fe: # sports top
        k_=B['ch'];w_=(.222*k_+.012,.202,.138*(.5+.5*k_)+.012);add(4,12,1,.03,c(0,.01,-.012),w_,Rc,.015,.085)
        for s in(1,-1):ell(12,1,.045,c(.078*s*k_,.012,.085*(.6+.4*k_)),(.088*(.6+.4*B['bust']),.082,.074*(.5+.5*B['bust'])),Rc);cone(12,1,.02,c(.105*s*k_,.09,.085*(.5+.5*k_)),c(.105*s*k_,.185,-.02),.020,.020)
    # equipment
    for pr in q['props']:
        k=pr[0]
        if k=='bar':   # centre, axis, plate radius, half length
            c0,ax,rad,hl=v(*pr[1]),unit(v(*pr[2])),pr[3],pr[4];add(3,8,4,0,c0-ax*hl,c0+ax*hl,I,.014,.004)
            for s in(1,-1):add(3,9,5,0,c0+ax*s*(hl-.17),c0+ax*s*(hl-.12),I,rad,.012);add(3,9,7,0,c0+ax*s*(hl-.115),c0+ax*s*(hl-.085),I,rad*.72,.010)
        elif k in('dl','dr'): # dumbbell held in a hand, along an axis
            c0=hands[k[1]]+v(*pr[2]);ax=unit(v(*pr[1]));add(3,8,4,0,c0-ax*.09,c0+ax*.09,I,.013,.004)
            for s in(1,-1):add(3,9,5,0,c0+ax*s*.062,c0+ax*s*.125,I,.056,.014);add(3,9,7,0,c0+ax*s*.121,c0+ax*s*.131,I,.032,.004)
        elif k=='box':add(2,10,pr[4],0,v(*pr[1]),pr[2],rot(*pr[3]),.018)
        elif k=='rod':add(3,11,pr[4],0,v(*pr[1]),v(*pr[2]),I,pr[3],min(.01,pr[3]*.4))
        elif k=='line': # a cable from a point to a hand (l, r) or to the middle of both (m)
            t=hands[pr[2]] if pr[2]!='m' else (hands['l']+hands['r'])/2;add(3,11,4,0,v(*pr[1]),t,I,.006,.002)
    return S,(HC,Rh,hr),q
class Renderer:
    def __init__(s):
        exe=os.path.join(HERE,'render')
        if not os.path.exists(exe):subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-fopenmp',exe+'.cpp','-o',exe])
        s.p=subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    def frame(s,pose,W=440,H=440,ss=2,az=30,el=8,dist=6.2,ta=(0,.92,0),fov=22):
        S,(HC,Rh,hr),q=build(pose);a,e=np.radians([az,el]);t=v(*ta);ro=t+dist*v(np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e))
        f=lambda x:' '.join('%.5g'%i for i in x)
        o=[f'{W} {H} {ss}',f([*ro,*t,fov]),f([*HC,*Rh[:,0],*Rh[:,1],*Rh[:,2],*hr]),f([q['blink'],q['mouth'],*q['look'],q['smile']]),str(len(S))]+['%d %d %d '%x[:3]+f(x[3:]) for x in S]
        s.p.stdin.write(('\n'.join(o)+'\n').encode());s.p.stdin.flush();n=W*H*4;return np.frombuffer(s.p.stdout.read(n),np.uint8).reshape(H,W,4)
