// Renders the Bitewise mascot from a list of simple shapes, as smooth blended solids (signed distance fields).
// Reads frames from stdin, writes raw RGBA to stdout. Build: g++ -O3 -march=native -ffast-math -fopenmp render.cpp -o render
#include <cmath>
#include <cstdio>
#include <vector>
#include <algorithm>
using namespace std;
struct V{float x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator*(V a,float s){return{a.x*s,a.y*s,a.z*s};}
static inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline float len(V a){return sqrtf(dot(a,a));}
static inline V norm(V a){return a*(1/max(len(a),1e-9f));}
static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline float cl(float x,float a=0,float b=1){return x<a?a:x>b?b:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline V mix(V a,V b,float t){return a*(1-t)+b*t;}
// type: 0 ellipsoid, 1 round cone, 2 box, 3 cylinder (flat ends), 4 band of an ellipsoid, 5 flat ended cone
struct P{int type,group,mat;float k;V a,b,X,Y,Z;float r1,r2;V c;float R;};
static inline V loc(const P&p,V q){q=q-p.a;return{dot(q,p.X),dot(q,p.Y),dot(q,p.Z)};}
static float sd(const P&p,V q){
  switch(p.type){
  case 0:case 4:{V l=loc(p,q);V u{l.x/p.b.x,l.y/p.b.y,l.z/p.b.z},w{u.x/p.b.x,u.y/p.b.y,u.z/p.b.z};float k0=len(u),k1=len(w);float d=k1<1e-6f?-min(p.b.x,min(p.b.y,p.b.z)):k0*(k0-1)/k1;
    if(p.type==4){float s=fabsf(l.y-p.r1)-p.r2;float m=.008f;float a=max(d,s);if(d>-m&&s>-m)a=len({max(d+m,0.f),max(s+m,0.f),0})-m;return a;}return d;}
  case 1:{V ba=p.b-p.a;float l2=dot(ba,ba),rr=p.r1-p.r2,a2=l2-rr*rr,il2=1/l2;V pa=q-p.a;float y=dot(pa,ba),z=y-l2;V t=pa*l2-ba*y;float x2=dot(t,t),y2=y*y*l2,z2=z*z*l2;float k=(rr>0?1:rr<0?-1:0)*rr*rr*x2;
    if((z>0?1:z<0?-1:0)*a2*z2>k)return sqrtf(x2+z2)*il2-p.r2;if((y>0?1:y<0?-1:0)*a2*y2<k)return sqrtf(x2+y2)*il2-p.r1;return(sqrtf(x2*a2*il2)+y*rr)*il2-p.r1;}
  case 2:{V l=loc(p,q);V d{fabsf(l.x)-p.b.x+p.r1,fabsf(l.y)-p.b.y+p.r1,fabsf(l.z)-p.b.z+p.r1};V m{max(d.x,0.f),max(d.y,0.f),max(d.z,0.f)};return len(m)+min(max(d.x,max(d.y,d.z)),0.f)-p.r1;}
  case 3:{V ba=p.b-p.a;float L=len(ba);V u=ba*(1/L),pa=q-p.a;float h=dot(pa,u);float r=len(pa-u*h)-p.r1+p.r2,y=fabsf(h-L/2)-L/2+p.r2;return min(max(r,y),0.f)+sqrtf(max(r,0.f)*max(r,0.f)+max(y,0.f)*max(y,0.f))-p.r2;}
  case 5:{V ba=p.b-p.a;float rba=p.r2-p.r1,baba=dot(ba,ba);V pa=q-p.a;float papa=dot(pa,pa),paba=dot(pa,ba)/baba;float x=sqrtf(max(papa-paba*paba*baba,0.f));float cax=max(0.f,x-(paba<.5f?p.r1:p.r2)),cay=fabsf(paba-.5f)-.5f,k=rba*rba+baba,f=cl((rba*(x-p.r1)+paba*baba)/k),cbx=x-p.r1-f*rba,cby=paba-f;float s=(cbx<0&&cay<0)?-1:1;return s*sqrtf(min(cax*cax+cay*cay*baba,cbx*cbx+cby*cby*baba))-.006f;}
  }return 1e9;}
static const int G=16;
struct Hit{float d;int mat;};
static inline Hit mapf(const vector<P>&ps,const int*id,int n,V q){float g[G],k0;int m[G];for(int i=0;i<G;i++)g[i]=1e9;
  for(int i=0;i<n;i++){const P&p=ps[id[i]];float d=sd(p,q);int j=p.group;if(g[j]>1e8){g[j]=d;m[j]=p.mat;}else{k0=p.k;float h=max(k0-fabsf(g[j]-d),0.f)/max(k0,1e-6f);if(d<g[j])m[j]=p.mat;g[j]=min(g[j],d)-h*h*k0*.25f;}}
  Hit r{1e9,0};for(int i=0;i<G;i++)if(g[i]<r.d){r.d=g[i];r.mat=m[i];}return r;}
static inline int cull(const vector<P>&ps,V o,V d,float tmax,float w,int*out){int n=0;for(int i=0;i<(int)ps.size();i++){V c=ps[i].c-o;float t=cl(dot(c,d),0,tmax);float R=ps[i].R+ps[i].k+w;V e=c-d*t;if(dot(e,e)<R*R)out[n++]=i;}return n;}
int main(){int W,H,S;while(scanf("%d %d %d",&W,&H,&S)==3){
  V ro,ta;float fov;scanf("%f %f %f %f %f %f %f",&ro.x,&ro.y,&ro.z,&ta.x,&ta.y,&ta.z,&fov);
  V hc,hx,hy,hz,hr;for(V*v:{&hc,&hx,&hy,&hz,&hr})scanf("%f %f %f",&v->x,&v->y,&v->z);
  float blink,mouth,lookx,looky,smile;scanf("%f %f %f %f %f",&blink,&mouth,&lookx,&looky,&smile);
  int n;scanf("%d",&n);vector<P>ps(n);for(P&p:ps){scanf("%d %d %d %f",&p.type,&p.group,&p.mat,&p.k);for(V*v:{&p.a,&p.b,&p.X,&p.Y,&p.Z})scanf("%f %f %f",&v->x,&v->y,&v->z);scanf("%f %f",&p.r1,&p.r2);
    if(p.type==0||p.type==4){p.c=p.a;p.R=max(p.b.x,max(p.b.y,p.b.z));}else if(p.type==2){p.c=p.a;p.R=len(p.b);}else{p.c=(p.a+p.b)*.5f;p.R=len(p.b-p.a)/2+max(p.r1,p.r2)*(p.type==1?1.f:1.02f)+.01f;}}
  V fw=norm(ta-ro),rt=norm(cross(fw,{0,1,0})),up=cross(rt,fw);float f=1/tanf(fov*.00872665f);
  V key=norm(rt*-.55f+V{0,1,0}*.95f-fw*.75f),rim=norm(rt*.8f+V{0,.55f,0}+fw*.75f),fill=norm(rt*.8f-fw*.6f+V{0,.1f,0});
  int w=W*S,h=H*S;vector<float>acc(W*H*4,0.f);
  #pragma omp parallel for schedule(dynamic,2)
  for(int Y=0;Y<H;Y++)for(int X=0;X<W;X++){float A[4]={0,0,0,0};
   for(int s=0;s<S*S;s++){float px=(2*(X*S+s%S+.5f)-w)/h,py=-(2*(Y*S+s/S+.5f)-h)/h;V rd=norm(fw*f+rt*px+up*py);int id[256];int m=cull(ps,ro,rd,50,.004f,id);
    float t=0;bool hit=false;Hit q{};if(m){t=1e9;for(int i=0;i<m;i++){const P&p=ps[id[i]];t=min(t,max(0.f,dot(p.c-ro,rd)-p.R-p.k));}for(int i=0;i<110;i++){q=mapf(ps,id,m,ro+rd*t);if(q.d<.0006f){hit=true;break;}t+=q.d*.85f;if(t>12)break;}}
    float gt=rd.y<-1e-4f?-ro.y/rd.y:1e9;
    if(hit&&t<gt+.02f){V p=ro+rd*t;const float e=.0012f;V k1{1,-1,-1},k2{-1,-1,1},k3{-1,1,-1},k4{1,1,1};
     V N=norm(k1*mapf(ps,id,m,p+k1*e).d+k2*mapf(ps,id,m,p+k2*e).d+k3*mapf(ps,id,m,p+k3*e).d+k4*mapf(ps,id,m,p+k4*e).d);
     int a2[256];int an=0;for(int i=0;i<n;i++)if(len(ps[i].c-p)<ps[i].R+ps[i].k+.3f)a2[an++]=i;
     float ao=0,sc=1;for(int i=1;i<=5;i++){float hh=.012f+.045f*i;ao+=(hh-min(hh,mapf(ps,a2,an,p+N*hh).d))*sc;sc*=.72f;}ao=cl(1-1.9f*ao);
     ao*=.75f+.25f*cl(p.y*4);
     int sh[256];int sn=cull(ps,p,key,3,.2f,sh);float sd_=1,st=.02f;for(int i=0;i<40&&st<2.2f;i++){float d=mapf(ps,sh,sn,p+N*.006f+key*st).d;sd_=min(sd_,7*d/st);if(sd_<.005f)break;st+=cl(d,.015f,.12f);}sd_=cl(sd_);sd_=sd_*sd_*(3-2*sd_);
     V alb,dk;float gl=.35f,sp=40;switch(q.mat){
      case 0:alb={.0035f,.49f,.462f};dk={.0f,.125f,.135f};gl=.035f;sp=9;break;
      case 1:alb={.74f,.77f,.76f};dk={.30f,.34f,.35f};gl=.0f;break;
      case 2:alb={.92f,.92f,.90f};dk={.45f,.48f,.52f};gl=.25f;break;
      case 3:alb={.50f,.80f,.20f};dk={.14f,.36f,.10f};gl=.35f;break;
      case 4:alb={.62f,.65f,.65f};dk={.22f,.24f,.25f};gl=.25f;sp=30;break;
      case 5:alb={.085f,.095f,.10f};dk={.03f,.035f,.04f};gl=.06f;sp=12;break;
      case 6:alb={.17f,.19f,.20f};dk={.06f,.07f,.08f};gl=.03f;sp=12;break;
      default:alb={.80f,.83f,.82f};dk={.28f,.31f,.32f};gl=.03f;}
     // the face: two upright pills and a short line for a mouth
     if(q.mat==0){V l=p-hc;V u{dot(l,hx)/hr.x,dot(l,hy)/hr.y,dot(l,hz)/hr.z};if(u.z>.1f&&dot(u,u)<1.2f){
       auto ink=[&](float a){alb=mix(alb,{.010f,.022f,.024f},a);dk=mix(dk,{.008f,.016f,.018f},a);gl*=1-a;};
       for(int sx=-1;sx<=1;sx+=2){float ex=u.x-.27f*sx-lookx*.05f,ey=u.y-.07f-looky*.05f,hh=.115f*max(blink,.02f);float d=sqrtf(ex*ex+powf(max(fabsf(ey)-hh,0.f),2))-.085f*(blink<.3f?.45f:1.f);ink(1-ss(-.012f,.012f,d));}
       float mx=u.x-lookx*.03f,wd=.15f,cy=-.315f+.55f*smile*mx*mx*1.6f,op=mouth*.09f*sqrtf(max(0.f,1-mx*mx/(wd*wd*1.3f)));float my=u.y-cy+op;float d=sqrtf(powf(max(fabsf(mx)-wd,0.f),2)+powf(max(fabsf(my)-op,0.f),2))-.030f;ink(1-ss(-.012f,.012f,d));
      }}
     float nl=dot(N,key),di=cl(nl*.75f+.25f)*(.25f+.75f*sd_);float fl=cl(dot(N,fill)*.5f+.5f),sk=.5f+.5f*N.y;V H1=norm(key-rd);float spc=powf(cl(dot(N,H1)),sp)*gl*sd_;float fr=powf(1-cl(-dot(N,rd)),3.2f);float ri=cl(dot(N,rim))*fr;
     V c=mix(dk,alb,cl(di*1.05f))*(.30f+.95f*di)+alb*(.20f*fl*ao+.17f*sk*ao);c=c*(.45f+.55f*ao);c=c+V{1,1,.97f}*(spc*.9f)+alb*(ri*.9f*(.4f+.6f*ao));
     c=V{c.x/(1+c.x*.16f),c.y/(1+c.y*.16f),c.z/(1+c.z*.16f)};
     A[0]+=powf(cl(c.x),.4545f);A[1]+=powf(cl(c.y),.4545f);A[2]+=powf(cl(c.z),.4545f);A[3]+=1;
    }else if(gt<30){V p=ro+rd*gt;int a2[256];int an=0;for(int i=0;i<n;i++)if(len(ps[i].c-p)<ps[i].R+.34f)a2[an++]=i;if(an){float o=0;for(int i=1;i<=4;i++){float hh=.05f*i;o+=(hh-min(hh,max(0.f,mapf(ps,a2,an,p+V{0,hh,0}).d)))/hh*.25f;}A[3]+=cl(o)*.5f;}}
   }for(int i=0;i<4;i++)acc[(Y*W+X)*4+i]=A[i]/(S*S);}
  vector<unsigned char>o(W*H*4);for(int i=0;i<W*H;i++){float a=acc[i*4+3];for(int j=0;j<3;j++)o[i*4+j]=a>0?(unsigned char)(cl(acc[i*4+j]/a)*255+.5f):0;o[i*4+3]=(unsigned char)(cl(a)*255+.5f);}
  fwrite(o.data(),1,o.size(),stdout);fflush(stdout);}}
