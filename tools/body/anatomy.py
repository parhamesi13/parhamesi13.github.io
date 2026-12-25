"""The human body as parts: soft body first, then every muscle you can see, following the numbers of each body type."""
import subprocess,os,numpy as np
D=os.path.dirname(os.path.abspath(__file__))
BACK,SHOULDERS,CHEST,BICEPS,TRICEPS,FOREARMS,ABS,QUADS,HAMS,GLUTES,CALVES,OTHER=1,2,3,4,5,6,7,8,9,10,11,12
NAMES=dict(back=1,shoulders=2,chest=3,biceps=4,triceps=5,forearms=6,abs=7,quads=8,hamstrings=9,glutes=10,calves=11)
BM=dict(sh=1,ch=1,wa=1,hi=1,ar=1,th=1,ca=1,fat=0,cut=.6,bust=0);BF=dict(sh=.84,ch=.83,wa=.82,hi=1.03,ar=.76,th=.98,ca=.92,fat=0,cut=.35,bust=.5)
v=lambda *a:np.array(a,float)
class Body:
    def __init__(s,sex='m',**k):
        s.f=sex=='f';s.k={**(BF if s.f else BM),**k};s.p=[];s.ids={}
        s.make()
    def add(s,g,name,a,m,b,r,n=(0,0,1),q=1,flat=1,e0=.15,e1=.15,k=.012):
        """a muscle or soft part and its mirror. a to b bending towards m, r its thickest half width"""
        a,m,b,n=[np.array(x,float) for x in(a,m,b,n)];c=2*m-(a+b)/2
        for sd in(1,-1):
            w=v(sd,1,1);i=-1 if name is None else s.ids.setdefault((name,sd),len(s.ids))
            s.p.append((i,g,k,r*e0,r*e1,r*(1-(e0+e1)/2),q,flat,*(n*w),*(a*w),*(c*w),*(b*w)))
    def soft(s,a,b,r0,r1,m=None,bulge=0,flat=1,n=(0,0,1),q=1):
        a,b=np.array(a,float),np.array(b,float);m=(a+b)/2 if m is None else np.array(m,float);c=2*m-(a+b)/2;n=np.array(n,float)
        for sd in((1,-1) if abs(a[0])+abs(b[0])+abs(m[0])>1e-9 else(1,)):
            w=v(sd,1,1);s.p.append((-1,0,0,r0,r1,bulge,q,flat,*(n*w),*(a*w),*(c*w),*(b*w)))
    def make(s):
        k=s.k;sh,ch,wa,hi,ar,th,ca,fat,bust=[k[x] for x in('sh','ch','wa','hi','ar','th','ca','fat','bust')];f=s.f;A,S=s.add,s.soft
        mu=lambda x:.55+.45*x                       # bones change less than muscles
        # head and neck
        hs=.95 if f else 1
        H=lambda x,y,z:v(x*hs,1.688-(.018 if f else 0)+(y-1.688)*hs,z*hs)
        S(H(0,1.722,-.022),H(0,1.700,.012),.081*hs,.076*hs,flat=1.10)
        S(H(0,1.66,.030),H(0,1.606,.048),.060*hs,.030*hs);S(H(.036,1.665,.020),H(.018,1.600,.044),.032*hs,.020*hs)
        S(H(.076,1.70,-.012),H(.075,1.665,-.006),.010,.007,flat=1.6)          # ears
        S(H(0,1.690,.086),H(0,1.655,.097),.006,.0095);S(H(.036,1.708,.070),H(.012,1.712,.080),.008,.008)
        S(H(.040,1.668,.052),H(.030,1.652,.056),.016,.012);S(H(.016,1.628,.076),H(0,1.629,.080),.005,.007)
        nr=(.053 if not f else .043)*(.7+.3*sh)*(1+.10*fat);S((0,1.46,-.022),(0,1.62,-.008),nr*1.12,nr*.98)
        # trunk
        cw=.134*ch;cd=.100*(.55+.45*ch)
        S((0,1.40,-.022),(0,1.22,-.006),cd*.98,cd*1.02);S((cw*.34,1.385,-.020),(cw*.40,1.20,-.004),cd*.86,cd*.84,bulge=.004)
        S((cw*.58,1.36,-.022),(cw*.62,1.18,-.006),cd*.60,cd*.52)
        ww=.122*wa;wd=.078*(.62+.38*min(wa,1.5))
        S((0,1.20,-.002),(0,1.00,-.004),wd*1.02,wd*1.06);S((max(0,ww-wd*.82),1.17,-.004),(max(0,ww-wd*.82),1.02,-.006),wd*.82,wd*.86)
        hw=.166*hi;S((min(hw*.36,ww*.42),1.01,-.012),(hw*.50,.90,-.012),.074*mu(min(hi,wa+.1)),.084*mu(hi));S((0,1.0,-.01),(0,.90,-.008),.080,.074)
        if f:S((0,1.767,-.085),(0,1.772,-.090),.030,.030)          # hair up
        # shoulders, arms
        sx=.158*sh+.022;J=v(sx,1.437,-.018);s.J=J;am=ar**.8
        wide=max(0,ww+.055*am-.205)+max(0,hw+.02-.24)*.8
        E=J+v(.098+wide*.55,-.277,-.008);Wr=E+v(.062+wide*.32,-.235,.034)
        T=lambda t,o,z:J+(E-J)*t+v(.943,.334,0)*o+v(0,0,z);U=lambda t,o,z:E+(Wr-E)*t+v(.967,.255,-.0)*o+v(0,0,z)
        S(J,E,.030*mu(ar),.029*mu(ar));S(E,Wr,.029*mu(ar),.0195*mu(ar),flat=.86);S((.02,1.452,.012),(sx-.01,1.462,-.004),.010,.012)
        # hand, palm turned half forward
        dn=(Wr-E)/np.linalg.norm(Wr-E);sd=v(.80,.21,-.56);hz=(.9 if f else 1)
        S(Wr,Wr+dn*.075*hz,.019,.030*hz,flat=.52,n=(.56,0,.83));
        for i,(o,l) in enumerate(((.024,.060),(.008,.070),(-.008,.066),(-.022,.052))):
            a=Wr+dn*.080*hz-sd*o*hz;S(a,a+(dn+v(-.05,0,.10)-sd*o*1.6)*l*hz,.0085*hz,.0066*hz,m=a+(dn-sd*o*1.6)*l*.5*hz)
        a=Wr+dn*.022*hz-sd*.020;S(a,a+(dn*.058-sd*.036+v(0,0,.012))*hz,.0115*hz,.0075*hz)
        # legs
        hx=.088*(.6+.4*hi);HJ=v(hx,.925,-.008);tw=max(0,.082*th**.85-.080);K=v(.098+tw*.9,.500,.004);An=v(.112+tw*.95,.088,-.022)
        G=lambda t,o,z:HJ+(K-HJ)*t+v(o,0,z);C=lambda t,o,z:K+(An-K)*t+v(o,0,z)
        S(HJ+v(.004,-.02,0),K+v(0,.03,0),.066*th**.9,.041*mu(th));S(K+v(0,.03,.002),K+v(0,-.05,.0),.043*mu(th),.040*mu(ca));S(K+v(0,-.03,-.004),An,.040*mu(ca),.026*mu(ca))
        S(K+v(.004,.13,.004),K+v(.002,-.13,-.010),.046*mu(th)*(1+.18*fat),.043*mu(ca)*(1+.18*fat))
        S(K+v(0,.020,.034),K+v(0,-.012,.034),.019,.017)
        S(An+v(-.013,0,.002),An+v(-.012,-.006,.002),.022,.021);S(An+v(.014,-.008,-.004),An+v(.013,-.012,-.002),.019,.018)
        ft=v(.34,0,.94);S(An+v(0,-.045,-.022),An+v(0,-.058,-.024),.030,.030);S(An+v(0,-.02,.005),An+ft*.115+v(0,-.066,0),.031,.020,m=An+ft*.06+v(0,-.030,0));S(An+v(.0,-.066,0),An+ft*.092+v(0,-.068,0),.026,.036,flat=.62,n=(0,1,0))
        for i in range(5):
            o=(-.030+.0155*i);a=An+ft*(.130-.0024*i*i)+v(o*.94,-.074,-o*.34);S(a,a+ft*(.046-.004*i),(.0135 if i==0 else .0105-.0006*i),(.0115 if i==0 else .0085-.0005*i))
        # soft weight
        if fat>0:
            S((0,1.12+.02*fat,.034+.022*fat),(0,1.02,.044+.028*fat),.075+.055*fat*min(wa,2)*.7,.080+.062*fat*min(wa,2)*.7)
            S((ww*.60,1.10,.0),(ww*.62,1.02,.0),.05+.055*fat*wa*.55,.05+.058*fat*wa*.55)
            S((cw*.55,1.29,.06),(cw*.45,1.275,.065),.030+.030*fat,.030+.030*fat);S(H(0,1.625,.02),H(0,1.60,.03),.040+.012*fat,.026+.016*fat)
            S(HJ+v(.02,-.03,0),HJ+v(.004,-.20,0),.066*th+.018*fat,.050*th+.012*fat)
            S(T(.1,0,0),T(.95,0,0),.028*ar+.018*fat,.024*ar+.013*fat)
        if f:
            br=.040+.024*bust;bx=.066*(.55+.45*ch)+.012*bust
            S((bx*.95,1.345,.055),(bx,1.292-.006*bust,.074+.010*bust),br*.62,br,flat=.92)
            S(HJ+v(.036*hi,-.045,-.004),HJ+v(.030*hi,-.15,-.004),.046*hi,.042*hi)
        # ---- muscles
        m=.62+.38*ch*(1 if not f else .95);cx=cw/.130
        zf=lambda y,x:-.012+(cd*1.02+.004)*max(.05,1-(x/(cw*1.35))**2)**.5
        # chest: a fan from breastbone and collarbone to the upper arm
        ins=T(.24,-.012,.026);pr=.026*m*(.8 if f else 1)*(.6+.4*sh)
        for y0,x0,dz,r in((1.448,.075,.000,.8),(1.430,.022,.0,.95),(1.395,.010,.004,1.08),(1.355,.010,.006,1.12),(1.312,.013,.007,1.10),(1.275,.026,.004,.92),(1.258,.055,.0,.72)):
            a=v(x0*cx,y0,zf(y0,x0)-.004);b=ins+v(0,(y0-1.35)*.20,0);mm=(a+b)/2;mx=mm[0];mm=v(mx,mm[1]-.012+(y0-1.35)*.22,zf(1.33,mx)+.016+dz)
            A(CHEST,'pec',a,mm,b,pr*r*1.05,n=(.25,0,1),q=.85,flat=.62,e0=.5,e1=.38,k=.022)
        # shoulders, three heads
        dl=.0385*(.35+.65*ar)*(.5+.5*sh);D=T(.56,.012*am,.002)
        A(SHOULDERS,'d1',J+v(-.042,.020,.030),T(.20,.004,.044*am**.5),D+v(-.004,0,.010),dl*.92,n=(.4,.1,1),q=.80,flat=.78,e0=.3)
        A(SHOULDERS,'d2',J+v(-.012,.032,.002),T(.16,.040*am**.6,.004),D,dl*1.04,n=(1,.4,0),q=.78,flat=.80,e0=.35)
        A(SHOULDERS,'d3',J+v(-.050,.016,-.030),T(.20,.008,-.040*am**.5),D+v(-.004,0,-.010),dl*.92,n=(.4,.1,-1),q=.80,flat=.78,e0=.3)
        # upper arm
        ab=.0300*am**1.15
        A(BICEPS,'b1',T(.20,-.012,.022),T(.62,-.003,.030*am**.5),T(1.02,-.004,.018),ab*.98,n=(0,0,1),q=1.12,flat=.95)
        A(BICEPS,'b2',T(.22,-.022,.012),T(.62,-.021*am**.4,.022*am**.5),T(1.02,-.012,.016),ab*.82,n=(-.4,0,1),q=1.12,flat=.95)
        A(BICEPS,'br',T(.55,.012,.008),T(.80,.018*am**.4,.010),T(1.05,.004,.012),ab*.62,n=(1,0,.2),q=1,flat=.9)
        A(TRICEPS,'t1',T(.16,.012,-.016),T(.48,.023*am**.5,-.018*am**.5),T(.92,.010,-.018),ab*.90,n=(1,0,-1),q=.85,flat=.9)
        A(TRICEPS,'t2',T(.12,-.020,-.014),T(.52,-.020*am**.5,-.022*am**.5),T(.95,-.008,-.018),ab*1.02,n=(-.4,0,-1),q=.92,flat=.92)
        A(TRICEPS,'t3',T(.50,.002,-.022),T(.75,.002,-.026*am**.5),T(1.0,.0,-.018),ab*.62,n=(0,0,-1),q=1.1,flat=.7)
        # forearm
        fr=.0230*am**1.05
        A(FOREARMS,'f1',T(.80,.016,.008),U(.18,.022*am**.5,.016),U(.80,.010,.012),fr*.98,n=(1,0,.6),q=.72,flat=.9)
        A(FOREARMS,'f2',U(-.03,-.004,.010),U(.26,-.002,.026*am**.4),U(.90,.002,.012),fr*.82,n=(0,0,1),q=.72,flat=.85)
        A(FOREARMS,'f3',U(-.04,-.018,.0),U(.28,-.020*am**.5,.012),U(.92,-.008,.008),fr*.92,n=(-1,0,.4),q=.70,flat=.9)
        A(FOREARMS,'f4',U(-.04,.012,-.012),U(.28,.013*am**.5,-.016*am**.5),U(.92,.006,-.006),fr*.92,n=(.4,0,-1),q=.70,flat=.85)
        A(FOREARMS,'f5',U(-.02,-.010,-.014),U(.30,-.010,-.020*am**.5),U(.95,-.006,-.006),fr*.84,n=(-.3,0,-1),q=.70,flat=.85)
        # neck and traps
        A(OTHER,'scm',(.014,1.462,.030),(.034,1.53,.026),(.058*hs,1.632-(.018 if f else 0),-.018),.0125*(.6+.4*sh),n=(.6,0,1),flat=.8,e0=.5,e1=.6)
        tz=-.055*(.6+.4*ch)
        tr=.026*(.35+.65*sh)
        A(BACK,'tr1',(.014,1.60,-.050),(.052*(.6+.4*sh),1.507,-.036),J+v(-.030,.024,-.014),tr*1.15,n=(.3,1,-.5),q=.9,flat=.75,e0=.6,e1=.35,k=.03)
        zb=lambda x:-.022-(cd+.006)*max(.05,1-(x/(cw*1.42))**2)**.5
        for y0,yb,r in((1.545,1.450,.9),(1.48,1.440,1.05),(1.42,1.430,1.0),(1.36,1.415,.86),(1.29,1.405,.66),(1.22,1.40,.5)):
            a=v(.008,y0,-.045 if y0>1.5 else zb(0)+.006);b=v(sx*.60,yb,zb(sx*.60)+.0);mm=(a+b)/2;mm=v(mm[0]*.92,mm[1]+(.0 if y0>1.4 else -.004),zb(mm[0])-.004)
            A(BACK,'trap',a,mm,b,tr*1.35*r,n=(.1,0,-1),q=1,flat=.42,e0=.8,e1=.45,k=.03)
        A(BACK,'inf',(sx*.50,1.345,zb(sx*.50)),(sx*.72,1.372,zb(sx*.68)-.008),T(.14,-.010,-.030),.024*m,n=(.2,0,-1),q=.8,flat=.6,e0=.5)
        A(BACK,'ter',(sx*.54,1.285,zb(sx*.54)),(sx*.78,1.318,zb(sx*.68)-.004),T(.24,-.020,-.022),.021*m,n=(.2,0,-1),q=.8,flat=.65,e0=.5)
        # lats: a fan from the spine and hip up to the armpit
        la=T(.26,-.026,-.010);lw=(.35+.65*ch)
        for y0,x0,mx,my,r in((1.285,.020,.105,1.300,.9),(1.225,.018,.122,1.262,1.05),(1.16,.018,.128,1.222,1.05),(1.10,.022,.122,1.180,.95),(1.055,.040,.120,1.145,.75)):
            X=mx*cx*(.9+.1*sh);A(BACK,'lat',(x0,y0,zb(x0)+.010+(1.29-y0)*.10),(X,my,zb(min(X,cw*1.1))-.004+(1.29-my)*.05),la,.041*lw*r,n=(.5,0,-1),q=1,flat=.46,e0=.62,e1=.35,k=.032)
        A(BACK,'ere',(.022,1.24,zb(0)+.012),(.027,1.12,-.074*(.7+.3*min(wa,1.4))),(.024,.985,-.074),.026*(.5+.5*ch),n=(0,0,-1),q=1.1,flat=.7,e0=.5,e1=.6,k=.02)
        # belly
        az=.079*(.62+.38*min(wa,1.5));aw=[max(az+.016,cd*1.02),max(az+.006,cd*.92),az+.004]
        for i,(y0,y1) in enumerate(((1.252,1.202),(1.199,1.148),(1.145,1.090))):
            yc=(y0+y1)/2;x=.033*(.7+.3*ch);A(ABS,'ab%d'%i,(x-.0165,yc,aw[i]),(x,yc+.002,aw[i]+.003),(x+.0165,yc,aw[i]-.005),.0262,n=(0,0,1),q=1,flat=.46,e0=.9,e1=.8)
        A(ABS,'ab4',(.027,1.080,az+.002),(.027,1.010,az+.006),(.012,.905,.066),.0225,n=(0,0,1),q=.75,flat=.45,e0=.7,e1=.25)
        ox=ww/.122
        for i,(y0,y1,r) in enumerate(((1.215,1.100,.8),(1.170,1.055,.95),(1.120,1.015,1.0),(1.07,.985,.8))):
            A(ABS,'obl',(.121*ox*(1 if i else 1.02),y0,.004),(.104*ox,(y0+y1)/2+.004,.050*(.8+.2*ox)),(.066*min(ox,1.3),y1-.010,az-.012),.026*r,n=(.8,0,1),q=.9,flat=.5,e0=.6,e1=.45,k=.022)
        for i in range(4):
            y=1.300-.036*i;A(OTHER,'ser%d'%i,(cw*1.22-.004*i,y+.006,-.004),(cw*1.17-.003*i,y-.004,.034),(cw*.98-.004*i,y-.026,.060),.0135*(.6+.4*ch),n=(1,0,.6),q=.9,flat=.42,e0=.5,e1=.3)
        # hips and seat
        gl=.052*mu(hi)*(.55+.45*th);bz=-.055*mu(hi)
        for a,mm,b,r in(((.020,.985,-.062),(.070*mu(hi),.950,-.082*mu(hi)),(.128*mu(hi),.880,-.040),.86),((.018,.945,-.066),(.066*mu(hi),.905,-.100*mu(hi)),(.120*mu(hi),.845,-.042),1.),((.020,.905,-.062),(.064*mu(hi),.868,-.096*mu(hi)),(.108*mu(hi),.822,-.040),.88)):
            A(GLUTES,'glu',a,mm,b,gl*r*1.0,n=(.2,0,-1),q=.92,flat=.68,e0=.5,e1=.35,k=.045)
        A(GLUTES,'med',(.080*mu(hi),1.000,-.052),(.116*mu(hi),.955,-.046),(.138*mu(hi),.890,-.020),.028*mu(hi),n=(.8,0,-.8),q=.9,flat=.62,e0=.45,e1=.3)
        # thigh, front
        q_=.0445*th**1.05;ts=th**.5
        A(QUADS,'rf',G(.02,.006,.052),G(.46,.010,.066*ts),G(.93,.002,.036),q_*.84,n=(0,0,1),q=.95,flat=.80)
        A(QUADS,'vl',G(.10,.052*ts,.010),G(.55,.052*ts,.036*ts),G(.95,.024,.026),q_*1.04,n=(1,0,.6),q=1.0,flat=.80)
        A(QUADS,'vm',G(.42,-.018,.040),G(.80,-.030*ts,.044*ts),G(1.0,-.018,.030),q_*.80,n=(-.6,0,1),q=1.35,flat=.85)
        A(QUADS,'tfl',G(-.10,.048*hi,.026),G(.12,.056*ts*hi**.5,.026),G(.42,.056*ts,.016),q_*.55,n=(1,0,.5),q=.8,flat=.7)
        A(OTHER,'sar',G(-.12,.040,.042),G(.30,-.020,.056*ts),G(1.02,-.036,-.004),q_*.36,n=(-.4,0,1),q=1,flat=.7,e0=.6,e1=.5)
        A(OTHER,'ad1',(.018,.880,.030),G(.24,-.036*ts,.030*ts),G(.62,-.030,.018),q_*.88,n=(-.5,0,1),q=.72,flat=.85)
        A(OTHER,'ad2',(.018,.865,.0),G(.30,-.052*ts,-.004),G(.95,-.034,-.010),q_*.80,n=(-1,0,0),q=.66,flat=.8)
        # thigh, back
        A(HAMS,'h1',G(.14,.010,-.034),G(.55,.028*ts,-.046*ts),G(1.03,.032,-.018),q_*.86,n=(.4,0,-1),q=.95,flat=.86,e1=.22)
        A(HAMS,'h2',G(.14,-.006,-.036),G(.55,-.018*ts,-.048*ts),G(1.03,-.026,-.020),q_*.82,n=(-.3,0,-1),q=.92,flat=.86,e1=.22)
        # lower leg
        c_=.0360*ca**1.1;cs=ca**.5
        A(CALVES,'g1',C(-.05,-.014,-.026),C(.27,-.024*cs,-.036*cs),C(.62,-.006,-.026),c_*1.02,n=(-.4,0,-1),q=.92,flat=.84)
        A(CALVES,'g2',C(-.05,.016,-.026),C(.24,.022*cs,-.034*cs),C(.57,.006,-.026),c_*.96,n=(.4,0,-1),q=.90,flat=.84)
        A(CALVES,'so1',C(.18,.030*cs,-.012),C(.45,.026*cs,-.016),C(.88,.006,-.020),c_*.60,n=(1,0,-.4),q=.9,flat=.8)
        A(CALVES,'so2',C(.18,-.030*cs,-.012),C(.45,-.028*cs,-.012),C(.88,-.008,-.018),c_*.62,n=(-1,0,-.2),q=.9,flat=.8)
        A(CALVES,'ta',C(.03,.014,.018),C(.32,.016*cs,.026*cs),C(.92,-.004,.018),c_*.66,n=(.3,0,1),q=.75,flat=.8)
        A(CALVES,'pe',C(.02,.030,.0),C(.35,.034*cs,.006),C(.92,.014,-.004),c_*.52,n=(1,0,.2),q=.75,flat=.8)
        A(OTHER,'ach',C(.55,0,-.026),C(.78,0,-.026),C(1.06,0,-.034),.0105,n=(0,0,-1),flat=.8,e0=.8,e1=.9)
        s.cut=k['cut'];s.hipx=max(hw,hx+.052*ts+.045*th)+.03*fat+.022
    def draw(s,W=400,H=840,back=False,ss=3,az=0,span=1.90,cy=.905,naked=False):
        c=s.cut;fat=s.k['fat'];so=max(0,1-c*1.5)          # softer bodies blend the muscles together
        ks=.004+.045*so+.02*fat;sk=.008+.045*so+.03*fat
        sh=(1.008,.735,.12) if not s.f else (.992,.845,.38)
        o=[f"{W} {H} {ss} {np.radians(az)+(np.pi if back else 0)} {cy} {span} {int(s.f)}",f".03 .012 {ks} {sk} {.0015+.004*fat} {c}",f"{sh[0]} {sh[1]} {sh[2]} 1.235 1.345 {s.hipx}",str(len(s.p))]
        o+=[' '.join(f'{x:.5g}' for x in p) for p in s.p]
        r=subprocess.run([build()],input='\n'.join(o).encode(),stdout=subprocess.PIPE,check=True).stdout
        n=W*H*4;a=np.frombuffer(r[:n],np.uint8).reshape(H,W,4);return a,np.frombuffer(r[n:],np.uint8).reshape(H,W,12)
def build():
    b=f'{D}/sculpt';c=b+'.cpp'
    if not os.path.exists(b) or os.path.getmtime(b)<os.path.getmtime(c):subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp',c,'-o',b],check=True)
    return b
def tint(im,groups,levels,rgb=(10,186,181)):
    """colours the muscle groups given in levels, 0 to 1, and keeps their light and shade"""
    a=im.astype(np.float32).copy();w=sum(groups[...,NAMES[k]-1:NAMES[k]]/255*x for k,x in levels.items());l=a[...,:3].mean(-1,keepdims=True)/150
    c=np.array(rgb,np.float32)*np.minimum(l,1.15)+np.maximum(l-1.15,0)*200;a[...,:3]=a[...,:3]*(1-w*.92)+c*w*.92;return np.clip(a,0,255).astype(np.uint8)
