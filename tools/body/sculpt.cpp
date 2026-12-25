// Draws the human figures: a body of bones and soft parts with real muscles laid on it. Reads a list of parts from stdin, writes RGBA, then a map of muscle groups
#include <cstdio>
#include <cmath>
#include <vector>
#include <cstdint>
#include <algorithm>
using namespace std;
struct V{float x,y,z;};
static V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}static V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}static V operator*(V a,float s){return{a.x*s,a.y*s,a.z*s};}
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static float len(V a){return sqrtf(dot(a,a));}static V nrm(V a){float l=len(a);return l>1e-9f?a*(1/l):V{0,0,1};}
static float cl(float x,float a=0,float b=1){return x<a?a:x>b?b:x;}static float mix(float a,float b,float t){return a+(b-a)*t;}static float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static float smin(float a,float b,float k){float h=max(k-fabsf(a-b),0.f)/k;return min(a,b)-h*h*k*.25f;}
// one part. id<0 soft body, id>=0 a muscle. A curved spindle from p[0] to p[N-1], n is the side it faces
const int N=6;
struct P{int id,grp;float r0,r1,b,q,flat;V p[N],n;V c;float R;float k;V a0,a1,a2;float dev;int mi;};
static vector<P> ps;static int nm=0;static vector<int> grpOf;
struct H{float d,t,phi;V ax;};
static float prof(const P&s,float t){return mix(s.r0,s.r1,t*t*(3-2*t))+s.b*powf(max(0.f,sinf(3.14159265f*powf(cl(t,1e-4f,1),s.q))),.85f);}
static H part(const P&s,V q){float bd=1e9f,bt=0;V bv{},ba{};
 for(int i=0;i<N-1;i++){V a=s.p[i],ab=s.p[i+1]-a,ap=q-a;float l2=dot(ab,ab),h=cl(dot(ap,ab)/max(l2,1e-12f));V v=ap-ab*h;float d=dot(v,v);if(d<bd){bd=d;bt=(i+h)/(N-1);bv=v;ba=ab;}}
 {V A=s.a0-s.a1*2+s.a2,B=s.a1-s.a0;for(int k=0;k<2;k++){V D=B*2+A*(2*bt),Q=s.a0+B*(2*bt)+A*(bt*bt)-q;float dd=dot(D,D)+2*dot(Q,A);if(dd>1e-9f)bt=cl(bt-dot(Q,D)/dd);}bv=q-(s.a0+B*(2*bt)+A*(bt*bt));}
 ba=nrm((s.a1-s.a0)*(2*(1-bt))+(s.a2-s.a1)*(2*bt));V n=nrm(s.n-ba*dot(s.n,ba)),u=cross(ba,n);float r=max(prof(s,bt),.0008f),x=dot(bv,u),z=dot(bv,n),y=dot(bv,ba);float rz=r*s.flat;
 float e=sqrtf(x*x/(r*r)+z*z/(rz*rz)+y*y/(r*r)),g=sqrtf(x*x/(r*r*r*r)+z*z/(rz*rz*rz*rz)+y*y/(r*r*r*r));
 float d=g>1e-6f?e*(e-1)/g:-min(r,rz);return{d,bt,atan2f(x,z),ba};}
static float KB,KM,KS,SK,FAT,CUT;
struct F{float d,d1,d2;int m;int pi;float b;};
typedef vector<int> L_;static F field(V q,const L_&ls,bool full=false){static thread_local vector<float> md;md.assign(nm,1e3f);float b=1e3f;static thread_local vector<float> pd;if(full)pd.assign(ps.size(),1e3f);
 for(int i:ls){const P&s=ps[i];V ab=s.p[N-1]-s.p[0],ap=q-s.p[0];float h=cl(dot(ap,ab)/max(dot(ab,ab),1e-12f)),far=len(ap-ab*h)-s.dev;if(far>.004f&&far>(s.id<0?b:md[s.id])+s.k){continue;}if(far>.13f){if(s.id<0)b=min(b,far);else md[s.id]=min(md[s.id],far);continue;}
  float d=part(s,q).d;if(full)pd[i]=d;if(s.id<0)b=smin(b,d,s.k);else md[s.id]=smin(md[s.id],d,s.k);}
 F f{b,1e3f,1e3f,-1,-1,b};float m=1e3f;for(int i=0;i<nm;i++){float d=md[i];if(d<f.d1){f.d2=f.d1;f.d1=d;f.m=i;}else if(d<f.d2)f.d2=d;m=smin(m,d,KS);}
 f.d=smin(b,m,SK)-FAT;if(full){float bd=1e3f;for(size_t i=0;i<ps.size();i++)if(ps[i].id==f.m&&pd[i]<bd){bd=pd[i];f.pi=i;}}return f;}
static float h1(float x){x=sinf(x*127.1f)*43758.547f;return x-floorf(x);}static float n1(float x){float i=floorf(x),f=x-i;f=f*f*(3-2*f);return mix(h1(i),h1(i+1),f);}
int main(){int W,Hh,SS,np;float az,cy,span;int sex;float shY0,shY1,leg,tp0,tp1,hipx;
 if(scanf("%d %d %d %f %f %f %d",&W,&Hh,&SS,&az,&cy,&span,&sex)!=7)return 1;
 if(scanf("%f %f %f %f %f %f",&KB,&KM,&KS,&SK,&FAT,&CUT)!=6)return 1;
 if(scanf("%f %f %f %f %f %f",&shY0,&shY1,&leg,&tp0,&tp1,&hipx)!=6)return 1;
 if(scanf("%d",&np)!=1)return 1;ps.resize(np);
 for(auto&s:ps){if(scanf("%d %d %f %f %f %f %f %f %f %f %f",&s.id,&s.grp,&s.k,&s.r0,&s.r1,&s.b,&s.q,&s.flat,&s.n.x,&s.n.y,&s.n.z)!=11)return 1;V a[3];for(V&v:a)if(scanf("%f %f %f",&v.x,&v.y,&v.z)!=3)return 1;
  for(int i=0;i<N;i++){float t=i/float(N-1);s.p[i]=a[0]*((1-t)*(1-t))+a[1]*(2*t*(1-t))+a[2]*(t*t);}s.a0=a[0];s.a1=a[1];s.a2=a[2];{float mr=max(s.r0,s.r1)+s.b;s.k=s.id<0?(mr>.055f?KB*1.5f:min(KB,mr*1.1f)):s.k;}
  s.c=(s.p[0]+s.p[N-1]+s.p[N/2])*(1/3.f);s.R=0;float mr=(max(s.r0,s.r1)+s.b)*max(1.f,s.flat);for(V v:s.p)s.R=max(s.R,len(v-s.c)+mr);if(s.id>=0){nm=max(nm,s.id+1);}V ab=s.p[N-1]-s.p[0];float dv=0;for(V v:s.p){V ap=v-s.p[0];float h=cl(dot(ap,ab)/max(dot(ab,ab),1e-12f));dv=max(dv,len(ap-ab*h));}s.dev=dv+mr;}
 for(int i=0;i<np;i++){ps[i].mi=i;if(i&&ps[i].a0.x<0&&fabsf(ps[i].a0.x+ps[i-1].a0.x)<1e-5f)ps[i].mi=i-1;}
 int w=W*SS,h=Hh*SS;float ca=cosf(az),sa=sinf(az);V fw{-sa,0,-ca},rt{ca,0,-sa},up{0,1,0};float px=span/h;
 vector<float> col(size_t(w)*h*4,0.f);vector<uint8_t> gm(size_t(w)*h,0);
 const int TS=12;int tw=(w+TS-1)/TS,th=(h+TS-1)/TS;
 #pragma omp parallel for schedule(dynamic,2)
 for(int tj=0;tj<th;tj++)for(int ti=0;ti<tw;ti++){L_ ls,sl;{V m=rt*((ti*TS+TS*.5f-w*.5f)*px)+up*(cy+(h*.5f-tj*TS-TS*.5f)*px);for(size_t i=0;i<ps.size();i++){V d=ps[i].c-m;d=d-fw*dot(d,fw);if(len(d)<ps[i].R+.085f+TS*px*.71f)ls.push_back(i);}if(ls.empty())continue;}
 for(int j=tj*TS;j<min(h,tj*TS+TS);j++)for(int i=ti*TS;i<min(w,ti*TS+TS);i++){V o=rt*((i+.5f-w*.5f)*px)+up*(cy+(h*.5f-j-.5f)*px)-fw*.8f;float t=0;bool hit=false;float near=1;
  for(int k=0;k<140&&t<1.7f;k++){float d=field(o+fw*t,ls).d;near=min(near,d);if(d<.0005f){hit=true;break;}t+=max(d*.72f,.0006f);}
  if(!hit)continue;V q=o+fw*t;F f=field(q,ls,true);float e=.0016f;auto g=[&](float x,float y,float z){return field(q+V{x,y,z},ls).d;};
  V n=nrm({g(e,0,0)-g(-e,0,0),g(0,e,0)-g(0,-e,0),g(0,0,e)-g(0,0,-e)});
  bool mus=f.m>=0&&f.d1<f.b+.004f;float show=mus?cl(CUT*1.25f):0;int grp=f.pi>=0?ps[f.pi].grp:0;
  float sk=ss(.006f,-.004f,f.d1-f.b);show*=sk; // how clearly the muscle lies on top
  // fibres run along the muscle
  float fib=0,groove=0;if(f.pi>=0){bool mr=ps[f.pi].mi!=f.pi;const P&s=ps[ps[f.pi].mi];V q0=q,n0=n;if(mr){q0.x=-q0.x;n0.x=-n0.x;}H a=part(s,q0);float r=prof(s,a.t);float c=a.phi*r*620+3*n1(a.t*5+ps[f.pi].mi*7.3f);fib=(n1(c)-.5f)+.5f*(n1(c*2.3f+9)-.5f);fib*=ss(0,.12f,a.t)*ss(1,.88f,a.t);groove=1-ss(0,.0052f,f.d2-f.d1);groove=max(groove,(1-ss(0,.004f,fabsf(f.d1-f.b)))*.55f);
   V sd=nrm(cross(a.ax,n0));if(mr)sd.x=-sd.x;n=nrm(n+sd*(fib*.34f*show));}
  // clothes, worn close to the body
  int cloth=0;float ax=fabsf(q.x);{bool arm=(f.pi>=0&&(grp==4||grp==5||grp==6||grp==2))||q.y>9;float ay=fabsf(q.x);
   float top=shY0-(.012f+.045f*min(1.2f,FAT*230))*cosf(min(1.f,ax/.2f)*1.57f),bot=shY1+leg*(ax-.1f);if(q.y<top&&q.y>bot&&ay<hipx&&!(f.pi>=0&&(ps[f.pi].grp==6)))cloth=1;if(q.y<top&&q.y>top-.028f&&cloth)cloth=2;
   if(sex){float z=(n.z*ca+n.x*sa);bool bk=cosf(az)<0;float lo=tp0-.0f,hi=tp1-(bk?.02f:.012f)+.0f;float neck=bk?.10f:.105f;float edge=hi+.13f*ss(.048f,.075f,ax)-.0f;float st=ax>.062f&&ax<.092f?1:0;(void)z;
     (void)edge;(void)st;(void)neck;float u=(ax-.080f)/.020f;bool in=q.y>lo&&q.y<hi+.19f*expf(-u*u)+.022f*ss(.05f,.10f,ax)&&!arm&&q.y<1.56f;if(in)cloth=3;if(in&&q.y<lo+.022f)cloth=4;}
   {float hy=q.y+(sex?.018f:0),hl=mix(sex?1.60f:1.625f,1.768f-6*ax*ax,ss(-.045f,.062f,q.z));if(hy>1.58f&&hy>hl&&(f.pi<0||f.d1>f.b))cloth=5;}}
  float hem=1;if(cloth&&cloth<5){float e2=.009f;auto G=[&](float x,float y,float z){return field(q+V{x,y,z},ls).d;};n=nrm({G(e2,0,0)-G(-e2,0,0),G(0,e2,0)-G(0,-e2,0),G(0,0,e2)-G(0,0,-e2)});}
  float ao=0,sc=1;(void)hem;for(int k=1;k<=5;k++){float r=.006f*k*k*.6f+.004f;ao+=(r-field(q+n*r,ls).d)*sc;sc*=.62f;}ao=cl(1-ao*13);
  // light: a key from above left, soft fill, and a bright edge from behind
  V vw=fw*-1,Kd=nrm(rt*-.55f+up*.85f+vw*.75f),Fd=nrm(rt*.8f+up*.1f+vw*.5f);float nv=cl(dot(n,vw));float key=cl(dot(n,Kd)*.85f+.15f),fil=cl(dot(n,Fd));float rim=powf(1-nv,2.6f);V hv=nrm(Kd+vw);float sp=powf(cl(dot(n,hv)),26);
  float sh=1;{float tt=.02f;sl.clear();for(size_t z=0;z<ps.size();z++){V d=ps[z].c-q;float a=cl(dot(d,Kd),0,.35f);if(len(d-Kd*a)<ps[z].R+.06f)sl.push_back(z);}for(int k=0;k<14&&tt<.35f;k++){float d=field(q+Kd*tt+n*.004f,sl).d;sh=min(sh,cl(d*10/tt+.3f));tt+=max(d,.012f);}sh=.45f+.55f*sh;}
  float L=(.13f+.80f*key*sh+.17f*fil)*(.35f+.65f*ao);
  V bs=mus?V{.60f,.635f,.63f}:V{.44f,.475f,.475f};float mm=show;V al={mix(.52f,bs.x,mm),mix(.555f,bs.y,mm),mix(.55f,bs.z,mm)};
  float gr=groove*show;float A=(1-.62f*gr)*(1+fib*.20f*show);
  if(q.z>.03f&&q.y>1.6f&&!cloth){float hx=sex?.95f:1,ex=(ax/hx-.031f)/.0165f,yy=1.688f+(q.y+(sex?.018f:0)-1.688f)/hx,ey=(yy-1.7005f)/.0062f,by=(yy-1.7185f-.10f*(ax-.03f))/.0036f,bx=(ax/hx-.033f)/.018f;float dk=.55f*expf(-ex*ex-ey*ey)+.45f*expf(-bx*bx*bx*bx-by*by);float my=(yy-1.6285f)/.0022f,mx=ax/hx/.020f;dk+=.45f*expf(-my*my-mx*mx*mx*mx);A*=1-dk;}
  V c=al*(L*A)+V{.85f,.95f,.95f}*(rim*.42f*(.4f+.6f*ao))+V{1,1,1}*(sp*.13f*sh);
  if(cloth==5){float st=n1(atan2f(q.x,q.z+.02f)*46+3*n1(q.y*30));c=V{.105f,.118f,.12f}*((.35f+1.1f*L)*(.7f+.6f*st))+V{.8f,.95f,.95f}*(rim*.25f);grp=0;}
  else if(cloth){float y=cloth==2||cloth==4?1.55f:1;c=V{.080f,.095f,.098f}*((.35f+1.25f*L)*y)+V{.8f,.95f,.95f}*(rim*.16f);grp=0;}
  size_t o4=(size_t(j)*w+i)*4;col[o4]=c.x;col[o4+1]=c.y;col[o4+2]=c.z;col[o4+3]=1;bool on=!cloth&&f.pi>=0&&f.d1<f.b+.002f&&groove<.75f;gm[size_t(j)*w+i]=on?grp:0;}}
 vector<uint8_t> out(size_t(W)*Hh*4);vector<uint8_t> og(size_t(W)*Hh*12,0);
 for(int j=0;j<Hh;j++)for(int i=0;i<W;i++){float r=0,g=0,b=0,a=0;for(int y=0;y<SS;y++)for(int x=0;x<SS;x++){size_t k=(size_t(j*SS+y)*w+i*SS+x);r+=col[k*4];g+=col[k*4+1];b+=col[k*4+2];a+=col[k*4+3];int m=gm[k];if(m>0&&m<=12)og[(size_t(j)*W+i)*12+m-1]+=255/(SS*SS);}
  auto tone=[](float v){v=v*1.05f;return uint8_t(cl(powf(cl(v),.92f))*255+.5f);};size_t k=(size_t(j)*W+i)*4;if(a>0){out[k]=tone(r/a);out[k+1]=tone(g/a);out[k+2]=tone(b/a);out[k+3]=uint8_t(a/(SS*SS)*255);}}
 fwrite(out.data(),1,out.size(),stdout);fwrite(og.data(),1,og.size(),stdout);}
