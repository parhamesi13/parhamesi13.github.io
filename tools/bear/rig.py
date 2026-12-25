"""The bear's skeleton and solids. A pose is a dict of a few body positions; two-bone IK finds the elbows and knees."""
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

FUR,CREAM,EAR,NOSE,EYE,MOUTH,TANK,SHORTS,SHOE,SOLE,SOCK,BAND,STEEL,RUBBER,PAD,LIGHT=range(16)
OLD={4:STEEL,5:RUBBER,6:PAD,7:LIGHT}
def frame(d,x): # axes with y along d and z towards x
    d=unit(d);z=x-d*d.dot(x);z=unit(z) if np.linalg.norm(z)>.02 else unit(np.cross(d,v(1,0,.01)));return np.stack([np.cross(d,z),d,z],1)
def build(pose):
    q={**STAND,**pose};S=[];Ls=[]
    def add(t,g,m,k,a,b=(0,0,0),R=I,r1=0,r2=0,part=0,fl=(0,-1,0),dens=1):S.append((t,g,m,part,k,*a,*b,*R[:,0],*R[:,1],*R[:,2],r1,r2,*fl,dens))
    line=lambda pts,w=.8,tol=.02,m=0:Ls.append((w,tol,m,pts))
    P=v(*q['pel']);Rp=rot(*q['hip']);Rc=rot(*q['tor']);waist=P+Rp@v(0,.10,0);C=waist+unit(Rp@v(0,1,0)*.4+Rc@v(0,1,0)*.6)*.09+Rc@v(0,.17,0)
    c=lambda x,y,z:C+Rc@v(x,y,z);p=lambda x,y,z:P+Rp@v(x,y,z);dn=-Rc[:,1];dp=-Rp[:,1]
    T=lambda k,o,r,R=Rc,f=None:add(0,0,FUR,k,o,r,R,part=1,fl=dn if f is None else f)
    # torso
    T(.05,p(0,.03,0),(.158,.13,.125),Rp,dp);add(1,0,FUR,.07,p(0,.05,0),c(0,-.10,0),Rc,.156,.156,part=1,fl=dn);T(.07,c(0,.005,-.012),(.228,.195,.148))
    for s in(1,-1):
        T(.022,c(.094*s,.050,.090),(.108,.084,.068),Rc@rot(0,18*s,-10*s),unit(dn+Rc[:,0]*s*.5))
        T(.055,c(.158*s,-.03,-.03),(.074,.152,.086),Rc@rot(0,0,-14*s));add(1,0,FUR,.06,c(.05*s,.185,-.02),c(.182*s,.135,-.015),Rc,.076,.078,part=1,fl=unit(dn+Rc[:,0]*s*1.5))
        for i in range(3):T(.012,c(.043*s,-.098-.062*i,.118-.004*i),(.040,.030,.018))
    if not q.get('shirt',1):
        for s in(1,-1):
            line([c(s*x,y,.19) for x,y in((.012,-.018),(.05,-.036),(.10,-.034),(.15,-.012),(.185,.03))],1.5,.12)
            for i in range(3):line([c(s*x,-.128-.062*i+.006*np.cos(x*40),.16) for x in(.010,.03,.055,.078)],.8,.12)
            line([c(s*x,y,.14) for x,y in((.095,-.075),(.100,-.14),(.092,-.21),(.075,-.27))],.8,.12)
        line([c(0,y,.19) for y in(.08,.04,0,-.02)],.9,.12);line([c(0,y,.17) for y in(-.07,-.12,-.18,-.25)],.8,.12)
    nk=c(0,.20,0);add(1,0,FUR,.07,c(0,.12,-.01),c(0,.26,.010),Rc,.124,.128,part=1,fl=dn)
    # head
    Rh=Rc@rot(*q['head']);HC=nk+Rh@v(0,.190,.034);hs=1.13;h=lambda x,y,z:HC+Rh@v(x,y,z)*hs;hd=lambda k,o,r,m=FUR,R=Rh,de=1.6:add(0,13,m,k,h(*o),tuple(np.array(r)*hs),R,part=30,dens=de)
    hd(0,(0,.012,0),(.158,.146,.150));hd(.06,(0,.055,.045),(.105,.085,.095))
    for s in(1,-1):hd(.06,(.078*s,-.058,.030),(.086,.084,.098));hd(.018,(.122*s,.122,-.012),(.058,.060,.030),FUR,Rh@rot(0,14*s,-18*s));hd(.004,(.124*s,.119,.013),(.036,.038,.018),EAR,Rh@rot(0,14*s,-18*s),1.2)
    hd(.05,(0,.004,.120),(.045,.050,.060));hd(.028,(0,-.052,.128),(.078,.058,.080),CREAM);hd(.03,(0,-.088,.105),(.055,.036,.062),CREAM)
    add(0,14,NOSE,0,h(0,-.018,.205),(.043,.030,.026),Rh@rot(-14),part=31,dens=0);add(0,14,NOSE,.02,h(0,-.032,.203),(.022,.020,.020),Rh,part=31,dens=0)
    lx,ly=q['look'];mo=q['mouth'];sm=q['smile']
    for s in(1,-1):
        if q['blink']>.3:add(0,15,EYE,0,h((.066+.004*lx*s)*s,.028+.004*ly,.131),(.0265,.029,.022),Rh,part=32,dens=0)
        else:line([h(.063*s+.024*t,.026-.010*(1-t*t),.170) for t in np.linspace(-1,1,9)],1.1,.06)
        line([h(.063*s+.034*t+.004*s,.068+.006*sm-.010*t*t-.004*t*s,.165) for t in np.linspace(-1,1,9)],.9,.08)
    line([h(0,-.045,.225),h(0,-.066,.220)],.9,.05)
    line([h(.050*t,-.070-.015*(1-abs(2*abs(t)-1)**2)*1+.012*sm*abs(t)**2*1.5,.222-.055*t*t) for t in np.linspace(-1,1,25)],1.1,.05)
    # arms
    hands={}
    for s,hk,e,n in((1,'hl','el','l'),(-1,'hr','er','r')):
        t=v(*q[hk]);sh=c(.246*s,.105,-.01);up=unit(t-sh);sh=sh+Rc@v(0,.035,0)*max(0,up.dot(Rc@v(0,1,0)));E,H=ik(sh,t,UA,FA,v(*q[e]));hands[n]=H;d=unit(E-sh);f=unit(H-E)
        b=f-d*f.dot(d);b=unit(b) if np.linalg.norm(b)>.03 else unit(Rc@v(0,0,1)-d*d.dot(Rc@v(0,0,1)));R=frame(d,b);R2=frame(f,b);fl=(1-f.dot(d))/2;A=lambda t_,g,m,k,a,b_,R_,r1=0,r2=0,fl_=d:add(t_,g,m,k,a,b_,R_,r1,r2,part=2 if s>0 else 3,fl=fl_)
        A(0,0,FUR,.04,sh+d*.018,(.106,.112,.104),R);A(1,0,FUR,.03,sh,E,R,.080,.064);A(0,0,FUR,.035,sh+(E-sh)*.54+b*(.024+.014*fl),(.060,.092,.056+.014*fl),R);A(0,0,FUR,.04,sh+(E-sh)*.50-b*.026,(.062,.100,.054),R)
        A(1,0,FUR,.04,E,H,R2,.066,.050,f);A(0,0,FUR,.045,E+(H-E)*.30,(.074,.094,.068),R2,fl_=f)
        a=E+(H-E)*.80;add(5,2 if s>0 else 3,BAND,0,a,a+f*.050,R2,.061,.060,part=4,fl=f,dens=.8)
        op=q['ol'] if s>0 else q['o_r'];hc=H+f*.030;sd=R2[:,0];palm=b;D=lambda k,a_,r,R_=R2:add(0,0,FUR,k,a_,r,R_,part=5,fl=f,dens=1.2)
        D(.02,hc,(.062,.058,.052))
        if op>.5:
            for j in(-1.5,-.5,.5,1.5):add(1,0,FUR,.010,hc+f*.03+sd*.027*j,hc+f*(.084-.006*abs(j))+sd*.036*j,R2,.0235,.020,part=5,fl=f)
            add(1,0,FUR,.012,hc+v(*Rc@v(-s,0,0))*.03,hc+f*.026+(Rc@v(-s,0,0))*.082,R2,.022,.019,part=5,fl=f)
        else:
            for j in(-1.5,-.5,.5,1.5):add(1,0,FUR,.008,hc+f*.034+sd*.026*j-b*.004,hc+f*.026+sd*.026*j+b*.042,R2,.0235,.021,part=5,fl=unit(f+b))
            for j in(-1,0,1):line([hc+f*(.034+.030*np.cos(a_))+sd*.026*j+b*(.010+.050*np.sin(a_)) for a_ in np.linspace(-.7,1.7,8)],.7,.03)
    # legs
    for s,ft,kn,pt,yw in((1,'fl','kl','pl','yl'),(-1,'fr','kr','pr','yr')):
        hp=p(.092*s,-.035,0);K,A_=ik(hp,v(*q[ft]),TH,SH,v(*q[kn]));d=unit(K-hp);f=unit(A_-K);b=d-f*d.dot(f);b=unit(b) if np.linalg.norm(b)>.02 else unit(v(*q[kn]));R=frame(d,b);R2=frame(f,b);X=lambda t_,k,a,b_,R_,r1=0,r2=0,fl_=d:add(t_,0,FUR,k,a,b_,R_,r1,r2,part=10,fl=fl_)
        X(1,.05,hp,K,R,.116,.078);X(0,.05,hp+(K-hp)*.58+b*.026,(.086,.130,.066),R);X(1,.04,K,A_,R2,.076,.054,f);X(0,.05,K+(A_-K)*.33-b*.028,(.074,.112,.064),R2,fl_=f);X(0,.02,K+b*.020,(.050,.052,.058),R2,fl_=f)
        side=unit(Rp@v(s,0,0)-d*d.dot(Rp@v(s,0,0)));RS=np.stack([side,d,np.cross(side,d)],1);cut=.56
        add(1,1,SHORTS,.04,hp,hp+(K-hp)*(cut-.20),RS,.130,.130,part=11,fl=d);add(5,1,SHORTS,.03,hp+(K-hp)*.12,hp+(K-hp)*cut,RS,.126,.138,part=11,fl=d)
        e0=hp+(K-hp)*(cut-.045);line([e0+(RS[:,0]*np.cos(a)+RS[:,2]*np.sin(a))*.144 for a in np.linspace(0,2*np.pi,40)],.5,.02,-2)
        F=rot(q[pt],q[yw],0) if not np.ndim(q[pt]) else rot(*q[pt]);an=A_;o=lambda x,y,z:an+F@v(x,y,z)
        add(5,4+(s>0),SOCK,0,K+f*(SH-.125),K+f*(SH-.02),R2,.064,.060,part=12,fl=f,dens=.7)
        g=6 if s>0 else 7;add(0,g,SHOE,0,o(0,-.036,.050),(.060,.040,.120),F,part=20,fl=F[:,2],dens=.7);add(0,g,SHOE,.03,o(0,-.016,-.010),(.055,.052,.062),F,part=21,fl=F[:,1],dens=.7);add(0,g,SHOE,.03,o(0,-.018,.040),(.044,.040,.060),F@rot(16),part=20,dens=.5)
        for i in range(4):
            zz=.040+.022*i;yy=.026-.0085*i;line([o(x,yy-9*x*x,zz) for x in np.linspace(-.024,.024,7)],1.0,.04,SHOE)
    # shorts with a waistband and a cord
    add(4,1,SHORTS,.04,p(0,-.01,0),(.204,.192,.182),Rp,-.03,.115,part=13,fl=dp)
    line([p(.200*np.sin(a),.058,.184*np.cos(a)) for a in np.linspace(-np.pi,np.pi,60)],.5,.03,-2)
    for s in(1,-1):line([p(.012*s,.066,.186),p(.022*s,.030,.196),p(.026*s,-.020,.198),p(.034*s,-.050,.196)],1.2,.05,LIGHT)
    # equipment
    for pr in q['props']:
        k=pr[0];Q=lambda t_,g,m,k_,a,b_=(0,0,0),R=I,r1=0,r2=0:add(t_,g,m,k_,a,b_,R,r1,r2,part=40,dens=0)
        if k=='bar':
            c0,ax,rad,hl=v(*pr[1]),unit(v(*pr[2])),pr[3],pr[4];Q(3,8,STEEL,0,c0-ax*hl,c0+ax*hl,I,.015,.004)
            for s in(1,-1):Q(3,9,RUBBER,0,c0+ax*s*(hl-.17),c0+ax*s*(hl-.12),I,rad,.012);Q(3,10,LIGHT,0,c0+ax*s*(hl-.115),c0+ax*s*(hl-.085),I,rad*.55,.010)
        elif k in('dl','dr'):
            c0=hands[k[1]]+v(*pr[2]);ax=unit(v(*pr[1]));Q(3,8,STEEL,0,c0-ax*.09,c0+ax*.09,I,.014,.004)
            for s in(1,-1):Q(3,9,RUBBER,0,c0+ax*s*.066,c0+ax*s*.130,I,.060,.014)
        elif k=='box':Q(2,11,OLD.get(pr[4],PAD),0,v(*pr[1]),pr[2],rot(*pr[3]),.018)
        elif k=='rod':Q(3,12,OLD.get(pr[4],STEEL),0,v(*pr[1]),v(*pr[2]),I,pr[3],min(.01,pr[3]*.4))
        elif k=='line':
            t=hands[pr[2]] if pr[2]!='m' else (hands['l']+hands['r'])/2;Q(3,12,RUBBER,0,v(*pr[1]),t,I,.007,.002)
    zone=[*C,*Rc[:,0],*Rc[:,1],*Rc[:,2],*c(.252,.115,0),*c(-.252,.115,0),*c(0,.215,.02),*HC,*Rh[:,0],*Rh[:,1],*Rh[:,2],q.get('shirt',1),q['blink'],mo]
    return S,Ls,zone
class Renderer:
    def __init__(s):
        exe=os.path.join(HERE,'ink')
        if not os.path.exists(exe) or os.path.getmtime(exe)<os.path.getmtime(exe+'.cpp'):subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-fopenmp',exe+'.cpp','-o',exe])
        s.p=subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    def frame(s,pose,W=440,H=440,ss=3,az=30,el=8,dist=6.2,ta=(0,.92,0),fov=22,lw=1.5,fur=1):
        S,Ls,zn=build(pose);a,e=np.radians([az,el]);t=v(*ta);ro=t+dist*v(np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e));f=lambda x:' '.join('%.5g'%i for i in x)
        o=[f'{W} {H} {ss} {lw} {fur}',f([*ro,*t,fov]),f(zn),str(len(S))]+['%d %d %d %d '%x[:4]+f(x[4:]) for x in S]+[str(len(Ls))]+['%g %g %d %d '%(w,tol,m,len(pts))+' '.join(f(u) for u in pts) for w,tol,m,pts in Ls]
        s.p.stdin.write(('\n'.join(o)+'\n').encode());s.p.stdin.flush();n=W*H*4;return np.frombuffer(s.p.stdout.read(n),np.uint8).reshape(H,W,4)
