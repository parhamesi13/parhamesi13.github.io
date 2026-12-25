// Draws the Bitewise bear as a pen and ink picture. The body is a set of simple solids. Its fur strokes are fixed to
// the solids, so they move with the body and do not flicker. Reads frames from stdin, writes raw RGBA to stdout.
#include <random>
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
struct P{int type,group,mat,part;float k;V a,b,X,Y,Z;float r1,r2;V fl;float dens;V c;float R;};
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

enum{FUR=0,CREAM,EAR,NOSE,EYE,MOUTH,TANK,SHORTS,SHOE,SOLE,SOCK,BAND,STEEL,RUBBER,PAD,LIGHT,STRIPE,TONGUE,NM};
static V COL[NM]={{.80f,.585f,.35f},{.90f,.735f,.50f},{.62f,.40f,.25f},{.10f,.085f,.08f},{.07f,.055f,.05f},{.25f,.07f,.07f},{.95f,.93f,.88f},{.20f,.24f,.30f},{.95f,.94f,.90f},{.80f,.60f,.38f},{.96f,.95f,.92f},{.96f,.95f,.92f},{.72f,.75f,.76f},{.21f,.22f,.24f},{.27f,.29f,.32f},{.82f,.84f,.84f},{.13f,.72f,.70f},{.86f,.45f,.42f}};
static const V INK{.085f,.06f,.05f};
static const int G=17;struct Hit{float d;int i,g;};
// the frames of the chest and the head, for what is painted on the surface
struct Z{V C,cx,cy,cz,sl,sr,nk,H,hx,hy,hz;float shirt,blink,mouth;}z;
static float field(const vector<P>&ps,const int*id,int n,V q,Hit*o=nullptr){float g[G],nd[G];int m[G];for(int i=0;i<G;i++)g[i]=nd[i]=1e9;
  for(int i=0;i<n;i++){const P&p=ps[id[i]];float d=sd(p,q);int j=p.group;if(d<nd[j]){nd[j]=d;m[j]=id[i];}if(g[j]>1e8)g[j]=d;else{float h=max(p.k-fabsf(g[j]-d),0.f)/max(p.k,1e-6f);g[j]=min(g[j],d)-h*h*p.k*.25f;}}
  float r=1e9;int b=0;for(int i=0;i<G;i++)if(g[i]<r){r=g[i];b=i;}if(o)*o={r,r<1e8?m[b]:-1,b};return r;}
static inline int cull(const vector<P>&ps,V o,V d,float tmax,float w,int*out){int n=0;for(int i=0;i<(int)ps.size()&&n<250;i++){V c=ps[i].c-o;float t=cl(dot(c,d),0,tmax);float R=ps[i].R+ps[i].k+w;V e=c-d*t;if(dot(e,e)<R*R)out[n++]=i;}return n;}
// what the surface is made of at a point
static int paint(const P&p,V q){int m=p.mat;
  if(m==FUR&&(p.part==1||p.part==2)){V l=q-z.C;V u{dot(l,z.cx),dot(l,z.cy),dot(l,z.cz)};
    if(z.shirt>.5f){V n=q-z.nk;float sx=dot(n,z.cx),sy=dot(n,z.cy),sc=dot(n,z.cz);float a=min(len(q-z.sl),len(q-z.sr));bool front=u.z>0;
      float neck=sqrtf(sx*sx/(.105f*.105f)+sy*sy/(front?.155f*.155f:.085f*.085f));if(p.part==1&&a>.118f&&neck>1&&u.y<.21f)return(a<.130f||neck<1.12f)?STRIPE:TANK;}
    else if(u.z>.03f){float d=sqrtf(u.x*u.x+powf(u.y-.215f,2)),xx=fabsf(u.x)/.128f,w=.036f*(1-xx*xx);if(u.y<.16f&&fabsf(d-.135f)<w)return CREAM;}}
  if(p.group==13){V l=q-z.H;V u=V{dot(l,z.hx),dot(l,z.hy),dot(l,z.hz)}*.89f;
    if(z.mouth>.05f&&u.z>.10f){float w=.034f+.008f*z.mouth,h=.034f*z.mouth,y=u.y+.083f+h*.55f;float e=u.x*u.x/(w*w)+y*y/(h*h);if(y>h*.25f)e+=powf((y-h*.25f)/(h*.5f),2);if(e<1)return y<-h*.35f?TONGUE:MOUTH;}}
  if(m==SHOE){V l=loc(p,q);if(p.part!=21&&l.y<-.34f*p.b.y)return SOLE;if(p.part==20&&fabsf(l.z+.012f+.4f*l.y)<.012f&&l.y<.6f*p.b.y&&p.b.y<.0405f&&p.b.z>.1f)return STRIPE;if(p.part==21&&l.z<-.0f*p.b.z)return STRIPE;}
  if(m==BAND&&p.type==4){float y=(loc(p,q).y-p.r1)/p.r2;return fabsf(y)<.30f?STRIPE:BAND;}if(m==SOCK||m==BAND){V ba=p.b-p.a;float t=dot(q-p.a,ba)/dot(ba,ba);if(m==SOCK&&((t>.12f&&t<.24f)||(t>.34f&&t<.46f)))return STRIPE;if(m==BAND&&t>.38f&&t<.62f)return STRIPE;}
  if(m==SHORTS&&p.part==11){V l=q-p.a;float s=dot(l,p.X);if(s>p.r1*.955f)return STRIPE;}
  return m;}
struct S_{float t;V n;int part,mat,g;float sh;};
int main(){int W,H,S;float LW,FURD;while(scanf("%d %d %d %f %f",&W,&H,&S,&LW,&FURD)==5){
  auto rv=[](V&v){return scanf("%f %f %f",&v.x,&v.y,&v.z);};V ro,ta;float fov;rv(ro);rv(ta);scanf("%f",&fov);
  for(V*v:{&z.C,&z.cx,&z.cy,&z.cz,&z.sl,&z.sr,&z.nk,&z.H,&z.hx,&z.hy,&z.hz})rv(*v);scanf("%f %f %f",&z.shirt,&z.blink,&z.mouth);
  int n;scanf("%d",&n);vector<P>ps(n);for(P&p:ps){scanf("%d %d %d %d %f",&p.type,&p.group,&p.mat,&p.part,&p.k);for(V*v:{&p.a,&p.b,&p.X,&p.Y,&p.Z})rv(*v);scanf("%f %f",&p.r1,&p.r2);rv(p.fl);scanf("%f",&p.dens);
    if(p.type==0||p.type==4){p.c=p.a;p.R=max(p.b.x,max(p.b.y,p.b.z));}else if(p.type==2){p.c=p.a;p.R=len(p.b);}else{p.c=(p.a+p.b)*.5f;p.R=len(p.b-p.a)/2+max(p.r1,p.r2)*(p.type==1?1.f:1.02f)+.01f;}}
  int nl;scanf("%d",&nl);struct L{float w,tol;int m;vector<V>p;};vector<L>ls(nl);for(L&l:ls){int c;scanf("%f %f %d %d",&l.w,&l.tol,&l.m,&c);l.p.resize(c);for(V&v:l.p)rv(v);}
  V fw=norm(ta-ro),rt=norm(cross(fw,{0,1,0})),up=cross(rt,fw);float f=1/tanf(fov*.00872665f);int w=W*S,h=H*S;
  V key=norm(rt*-.60f+V{0,1,0}*.85f-fw*.75f);
  auto proj=[&](V p,float&x,float&y){V d=p-ro;float k=dot(d,fw);x=(dot(d,rt)/k*f*h+w)/2;y=(h-dot(d,up)/k*f*h)/2;return len(d);};
  vector<S_>gb(w*h);
  #pragma omp parallel for schedule(dynamic,8)
  for(int Y=0;Y<h;Y++)for(int X=0;X<w;X++){S_&o=gb[Y*w+X];o={1e9,{0,0,0},-1,-1,-1,0};float px=(2*(X+.5f)-w)/h,py=-(2*(Y+.5f)-h)/h;V rd=norm(fw*f+rt*px+up*py);int id[256];int m=cull(ps,ro,rd,50,.004f,id);if(!m)continue;
    float t=1e9;for(int i=0;i<m;i++){const P&p=ps[id[i]];t=min(t,max(0.f,dot(p.c-ro,rd)-p.R-p.k));}bool hit=false;for(int i=0;i<90;i++){float d=field(ps,id,m,ro+rd*t);if(d<.0008f){hit=true;break;}t+=d*.88f;if(t>12)break;}if(!hit)continue;
    V p=ro+rd*t;Hit q;field(ps,id,m,p,&q);const float e=.0025f;V k1{1,-1,-1},k2{-1,-1,1},k3{-1,1,-1},k4{1,1,1};V N=norm(k1*field(ps,id,m,p+k1*e)+k2*field(ps,id,m,p+k2*e)+k3*field(ps,id,m,p+k3*e)+k4*field(ps,id,m,p+k4*e));
    int a2[256];int an=0;for(int i=0;i<n&&an<250;i++)if(len(ps[i].c-p)<ps[i].R+ps[i].k+.16f)a2[an++]=i;float ao=0,sc=1;for(int i=1;i<=4;i++){float hh=.012f+.036f*i;ao+=(hh-min(hh,field(ps,a2,an,p+N*hh)))*sc;sc*=.75f;}ao=cl(1-2.3f*ao);
    int sh[256];int sn=cull(ps,p,key,2,.05f,sh);float sd_=1,st=.03f;for(int i=0;i<22&&st<1.4f;i++){float d=field(ps,sh,sn,p+N*.01f+key*st);sd_=min(sd_,9*d/st);if(sd_<.01f)break;st+=cl(d,.03f,.15f);}sd_=cl(sd_);
    bool hd=ps[q.i].group==13;if(hd){ao=.45f+.55f*ao;sd_=.5f+.5f*sd_;}float l=cl(dot(N,key)*.56f+.44f)*(.52f+.48f*sd_)*(.36f+.64f*ao);o={t,N,ps[q.i].part,paint(ps[q.i],p),q.g,l};}
  auto isfur=[](int m){return m==FUR||m==CREAM||m==EAR;};auto iscloth=[](int m){return m>=TANK&&m<=BAND||m==STRIPE||m==PAD||m==RUBBER;};
  float lw=LW*S;vector<V>c(w*h);vector<float>al(w*h,0.f);
  for(int i=0;i<w*h;i++){S_&s=gb[i];if(s.mat<0)continue;al[i]=1;V b=COL[s.mat];float l=s.sh;float k=.60f+.27f*ss(.10f,.36f,l)+.15f*ss(.42f,.72f,l);
    V o=b*k;o.x+=(1-k)*.07f;o.y+=(1-k)*.01f;if(s.mat==NOSE||s.mat==EYE){V Hv=norm(key*.8f-fw);float q=dot(s.n,Hv);if(s.mat==EYE){V H2=norm(key*-.75f-fw*1.1f);o=q>.945f?V{1,1,1}:dot(s.n,H2)>.985f?V{.55f,.50f,.47f}:b;}else o=mix(b,V{.62f,.58f,.56f},ss(.90f,.985f,q));}if(iscloth(s.mat)&&s.mat!=RUBBER){float X=i%w,Y=i/w,dk=1-l,sp=lw*3.1f;auto ha=[&](float q,float wd){q=q/sp;q-=floorf(q);return ss(wd+.12f,wd-.02f,fabsf(q-.5f)*2);};float a=0;if(dk>.50f)a=ha(X*.62f+Y*.78f,.10f+.34f*ss(.5f,.95f,dk))*ss(.50f,.60f,dk);if(dk>.70f)a=max(a,ha(X*.80f-Y*.60f,.08f+.30f*ss(.7f,1.f,dk))*ss(.70f,.78f,dk));o=mix(o,INK,a*.72f);}if(s.mat==STEEL)o=mix(b*.55f,V{.97f,.98f,.98f},ss(.35f,.75f,l));c[i]=o;}
  auto dab=[&](float x,float y,float r,V col,float a){int x0=max(0,(int)floorf(x-r)),x1=min(w-1,(int)ceilf(x+r)),y0=max(0,(int)floorf(y-r)),y1=min(h-1,(int)ceilf(y+r));for(int Y=y0;Y<=y1;Y++)for(int X=x0;X<=x1;X++){float d=(X+.5f-x)*(X+.5f-x)+(Y+.5f-y)*(Y+.5f-y);if(d<=r*r){int i=Y*w+X;c[i]=al[i]>0?mix(c[i],col,a):col;al[i]=1;}}};
  float ppm=f*h/2/len(ta-ro); // pixels in a metre
  // pen strokes, each one fixed to a spot on its solid
  for(int pass=0;pass<3;pass++)for(int pi=0;pi<n;pi++){const P&p=ps[pi];if(p.dens<=0)continue;mt19937 rg(pi*977+pass*31+7);auto U=[&]{return(rg()>>8)*(1.f/16777216);};
    float A;V ax;if(p.type==0||p.type==4)A=12.566f*powf((powf(p.b.x*p.b.y,1.6f)+powf(p.b.x*p.b.z,1.6f)+powf(p.b.y*p.b.z,1.6f))/3,.625f);else if(p.type==2)A=8*(p.b.x*p.b.y+p.b.y*p.b.z+p.b.x*p.b.z);else A=3.1416f*(p.r1+p.r2)*(len(p.b-p.a)+p.r1);
    int N=(int)(A*p.dens*FURD*(pass==0?11000:pass==1?9000:21000));
    for(int i=0;i<N;i++){float u1=U(),u2=U(),r1=U(),r2=U(),r3=U(),r4=U();V q,nn;
      if(p.type==0||p.type==4){float y=1-2*u1,r=sqrtf(max(0.f,1-y*y)),an=6.2832f*u2;V e{r*cosf(an),y,r*sinf(an)};if(p.type==4)e.y=cl(e.y,-1,1);q=p.a+p.X*(e.x*p.b.x)+p.Y*(e.y*p.b.y)+p.Z*(e.z*p.b.z);nn=norm(p.X*(e.x/p.b.x)+p.Y*(e.y/p.b.y)+p.Z*(e.z/p.b.z));}
      else if(p.type==2)continue;else{V d=norm(p.b-p.a);V x=norm(p.X-d*dot(p.X,d)),y=cross(d,x);float an=6.2832f*u2;nn=x*cosf(an)+y*sinf(an);float t=u1*1.08f-.04f;q=p.a+(p.b-p.a)*t+nn*(p.r1+(p.r2-p.r1)*t);}
      float vw=dot(nn,norm(ro-q));if(vw<-.12f)continue;float x,y;float t=proj(q,x,y);int X=(int)x,Y=(int)y;if(X<0||Y<0||X>=w||Y>=h)continue;S_*g=&gb[Y*w+X];
      if(g->mat<0||g->g!=p.group||fabsf(g->t-t)>.045f)continue;bool fur=isfur(g->mat),cloth=false;if(!fur&&!cloth)continue;
      V fl=p.group==13?norm(norm(q-(z.H+z.hz*.19f-z.hy*.01f))+z.hy*-.25f):p.fl;if(cloth)fl=norm(rt*.75f-up*.66f);V d=fl-g->n*dot(fl,g->n);d=norm(d);V sd2=cross(g->n,d);float j=(r1-.5f)*(cloth?.10f:p.group==13?.55f:.80f);d=norm(d*cosf(j)+sd2*sinf(j));
      float dk=1-g->sh,l,wd;V col;float a=1;bool face=p.group==13;float fs=face?.74f:1;
      if(cloth){if(pass!=2)continue;float need=.42f+.52f*r2;if(dk<need)continue;l=.012f+.012f*r3;wd=.15f;col=INK;a=.75f;}
      else if(pass==0){l=(.020f+.016f*r3)*fs;wd=.46f;col=COL[g->mat]*(r2<.5f?.84f-.16f*dk:1.0f);col.x+=.02f;if(r2<.5f&&dk<.22f&&r4<.55f)continue;a=.62f;}
      else if(pass==1){if(dk>.62f)continue;l=(.018f+.014f*r3)*fs;wd=.36f;col=mix(COL[g->mat],V{1,.93f,.78f},.26f+.18f*r2);a=.7f;}
      else{float edge=1-cl(vw*2.4f);float pr=.022f+.62f*powf(ss(.34f,1.f,dk),1.35f)+.26f*edge*edge;if(g->mat==CREAM)pr*=.45f;if(face)pr*=.9f;if(r2>pr)continue;l=(.015f+.020f*r3)*fs;wd=.19f+.10f*ss(.5f,.95f,dk);col=dk<.45f?V{.33f,.19f,.09f}:V{.15f,.09f,.06f};}
      float px=max(l*ppm,(cloth?3.f:4.f)*S*fs),r=wd*lw*.72f;V e=q+d*(px/ppm);float x2,y2;proj(e,x2,y2);float bx=(y2-y)*(r4-.5f)*.35f,by=-(x2-x)*(r4-.5f)*.35f;int K=max(4,(int)(px/max(.6f,r*.7f)));K=min(K,60);
      for(int s=0;s<=K;s++){float v=s/(float)K,iv=1-v;float X1=iv*iv*x+2*iv*v*((x+x2)/2+bx)+v*v*x2,Y1=iv*iv*y+2*iv*v*((y+y2)/2+by)+v*v*y2;int xi=(int)X1,yi=(int)Y1;if(xi<0||yi<0||xi>=w||yi>=h)break;S_&o=gb[yi*w+xi];if(o.mat>=0&&o.t<t-.05f)break;if(o.mat>=0&&o.g!=p.group&&o.t<t+.02f)break;if(o.mat>=0&&o.g==p.group&&isfur(o.mat)!=fur)break;if(o.mat<0&&(pass<2||cloth))break;
        float rr=r*(v<.25f?.55f+1.8f*v:powf(1-(v-.25f)/.75f,.8f))+.18f*S*.5f;dab(X1,Y1,rr,col,a);}}}
  // the drawn outline: heavy around the figure, finer inside
  vector<unsigned char>e1(w*h,0);
  #pragma omp parallel for
  for(int Y=1;Y<h-1;Y++)for(int X=1;X<w-1;X++){int i=Y*w+X;const S_&a=gb[i];int k=0;for(int d:{1,w}){const S_&b=gb[i+d];if((a.mat<0)!=(b.mat<0)){k=max(k,3);continue;}if(a.mat<0)continue;float gap=fabsf(a.t-b.t);bool ff=isfur(a.mat)&&isfur(b.mat)&&a.g!=b.g&&(a.g==0||b.g==0)&&(a.g==13||b.g==13);if(ff){if(gap>.10f)k=max(k,2);continue;}if(gap>.05f)k=max(k,3);else if(gap>.018f)k=max(k,2);else if(a.g!=b.g)k=max(k,2);else if(a.mat!=b.mat&&!(isfur(a.mat)&&isfur(b.mat)))k=max(k,(a.mat==MOUTH&&b.mat==TONGUE)||(b.mat==MOUTH&&a.mat==TONGUE)?0:1);else if(dot(a.n,b.n)<.90f-.0f&&!isfur(a.mat))k=max(k,1);}e1[i]=k;}
  for(int Y=0;Y<h;Y++)for(int X=0;X<w;X++){int k=e1[Y*w+X];if(k){float sh=gb[Y*w+X].mat>=0?1-gb[Y*w+X].sh:.5f;dab(X+.5f,Y+.5f,lw*(k==3?.62f+.25f*sh:k==2?.48f:.30f),INK,1);}}
  // drawn lines: mouth, fingers, laces, seams
  for(L&l:ls){int C=l.p.size();float tot=0;for(int i=0;i+1<C;i++){float x,y,x2,y2;float t1=proj(l.p[i],x,y),t2=proj(l.p[i+1],x2,y2);int K=max(2,(int)(hypotf(x2-x,y2-y)/.7f));for(int s=0;s<K;s++){float v=s/(float)K;tot+=hypotf(x2-x,y2-y)/K;float X1=x+(x2-x)*v,Y1=y+(y2-y)*v,t=t1+(t2-t1)*v;int xi=(int)X1,yi=(int)Y1;if(xi<0||yi<0||xi>=w||yi>=h)continue;S_&o=gb[yi*w+xi];if(o.mat<0||o.t<t-l.tol||o.t>t+.06f)continue;float g=(i+v)/(C-1);float tp=l.m<0?1:.45f+.55f*sinf(3.1416f*g);if(l.m==-2&&fmodf(tot,lw*6)>lw*3.4f)continue;V co=l.m<=0?INK:COL[l.m];if(l.m>0)dab(X1,Y1,lw*l.w*.6f+lw*.45f,INK,1);else dab(X1,Y1,lw*l.w*.6f*tp,co,1);}}
    if(l.m>0)for(int i=0;i+1<C;i++){float x,y,x2,y2;float t1=proj(l.p[i],x,y),t2=proj(l.p[i+1],x2,y2);int K=max(2,(int)(hypotf(x2-x,y2-y)/.7f));for(int s=0;s<K;s++){float v=s/(float)K,X1=x+(x2-x)*v,Y1=y+(y2-y)*v,t=t1+(t2-t1)*v;int xi=(int)X1,yi=(int)Y1;if(xi<0||yi<0||xi>=w||yi>=h)continue;S_&o=gb[yi*w+xi];if(o.mat<0||o.t<t-l.tol||o.t>t+.06f)continue;dab(X1,Y1,lw*l.w*.6f,COL[l.m],1);}}}
  vector<unsigned char>o(W*H*4);for(int Y=0;Y<H;Y++)for(int X=0;X<W;X++){V s{0,0,0};float a=0;for(int j=0;j<S;j++)for(int i=0;i<S;i++){int q=(Y*S+j)*w+X*S+i;s=s+c[q]*al[q];a+=al[q];}unsigned char*d=&o[(Y*W+X)*4];if(a>0){s=s*(1/a);d[0]=cl(s.x)*255+.5f;d[1]=cl(s.y)*255+.5f;d[2]=cl(s.z)*255+.5f;}d[3]=a/(S*S)*255+.5f;}
  fwrite(o.data(),1,o.size(),stdout);fflush(stdout);}}
