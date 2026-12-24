// a boxing glove for the right hand, as a solid. y: towards the knuckles, z: back of the hand, thumb at -x. metres
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;} V; typedef struct{float d; int m;} H; // m: 0 leather 1 strap 2 binding 3 lining
static inline V v(float x,float y,float z){V a={x,y,z};return a;} static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);} static inline V mul(V a,float k){return v(a.x*k,a.y*k,a.z*k);} static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline float len(V a){return sqrtf(dot(a,a));} static inline V unit(V a){float l=len(a);return mul(a,1.f/(l>1e-12f?l:1e-12f));} static inline V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float ss(float a,float b,float x){float t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);} static inline float mixf(float a,float b,float t){return a+(b-a)*t;}
static inline float smin(float a,float b,float k){float h=cl(.5f+.5f*(b-a)/k,0,1);return mixf(b,a,h)-k*h*(1-h);}
static inline float ell(V p,V c,V r){V q=sub(p,c); float k0=sqrtf((q.x/r.x)*(q.x/r.x)+(q.y/r.y)*(q.y/r.y)+(q.z/r.z)*(q.z/r.z)), k1=sqrtf((q.x/r.x/r.x)*(q.x/r.x/r.x)+(q.y/r.y/r.y)*(q.y/r.y/r.y)+(q.z/r.z/r.z)*(q.z/r.z/r.z)); return k1<1e-9f?-r.x:k0*(k0-1)/k1;}
static inline float cap(V p,V a,V b,float ra,float rb){V pa=sub(p,a),ba=sub(b,a); float h=cl(dot(pa,ba)/dot(ba,ba),0,1); return len(sub(pa,mul(ba,h)))-mixf(ra,rb,h);}
// noise
static inline float h3(int x,int y,int z){unsigned n=(unsigned)x*374761393u+(unsigned)y*668265263u+(unsigned)z*2147483647u; n=(n^(n>>13))*1274126177u; n^=n>>16; return (n&0xffffff)/16777215.f;}
static float vn(V p){int x=(int)floorf(p.x),y=(int)floorf(p.y),z=(int)floorf(p.z); float a=p.x-x,b=p.y-y,c=p.z-z; a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c); float r=0; for(int k=0;k<8;k++) r+=h3(x+(k&1),y+((k>>1)&1),z+(k>>2))*((k&1)?a:1-a)*((k&2)?b:1-b)*((k&4)?c:1-c); return r;}
static float fbm(V p,int o){float s=0,a=.5f; for(int i=0;i<o;i++){s+=a*(vn(p)-.5f);p=mul(p,2.03f);p.x+=7.1f;a*=.5f;} return s;}
// little cells like the grain of leather: distance to the nearest border
static float cells(V p){int x=(int)floorf(p.x),y=(int)floorf(p.y),z=(int)floorf(p.z); float a=9,b=9; for(int k=-1;k<2;k++)for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){int X=x+i,Y=y+j,Z=z+k; float dx=X+.5f+.8f*(h3(X,Y,Z)-.5f)-p.x,dy=Y+.5f+.8f*(h3(X+31,Y,Z)-.5f)-p.y,dz=Z+.5f+.8f*(h3(X,Y+57,Z)-.5f)-p.z,d=dx*dx+dy*dy+dz*dz; if(d<a){b=a;a=d;}else if(d<b)b=d;} return sqrtf(b)-sqrtf(a);}
#define CUFF (-.092f)
// the padded part, without the thumb
static float mitt(V p){
  float A=ell(p,v(0,.106f,.017f),v(.0655f,.084f,.0475f)), B=ell(p,v(0,.136f,-.010f),v(.0675f,.0535f,.0575f)), C=ell(p,v(.004f,.112f,-.041f),v(.0565f,.050f,.0300f)), D=ell(p,v(.006f,.040f,-.020f),v(.0480f,.043f,.0330f)), N=cap(p,v(0,-.030f,.001f),v(0,.050f,.004f),.0395f,.0430f);
  float d=smin(A,B,.036f); d=smin(d,N,.034f); d=smin(d,D,.022f); d=smin(d,C,.011f); return d; }
// the thumb: bent, a little thicker in the middle
static float thumb(V p){ V a=v(-.0165f,.0215f,-.0095f),b=v(-.0640f,.070f,-.0365f),c=v(-.0590f,.120f,-.0500f); // a bent line, cut into pieces
  float d=1; V o=a; float ro=.0200f; for(int i=1;i<=6;i++){float t=i/6.f; V q=add(add(mul(a,(1-t)*(1-t)),mul(b,2*t*(1-t))),mul(c,t*t)); float r=.0200f+.0062f*sinf(t*3.0f)-.0015f*t; float e=cap(p,o,q,ro,r); d=i==1?e:smin(d,e,.006f); o=q; ro=r;} return d; }
static float cuffr(float y,float an){ float t=cl((y-CUFF)/(.0f-CUFF),0,1); return mixf(.0535f,.0445f,t)*(1-.045f*cosf(2*an)*1.0f); }
static float base(V p,int*m){ float an=atan2f(p.z,p.x), r=sqrtf(p.x*p.x+p.z*p.z), R=cuffr(p.y,an), tube=fmaxf(r-R,fmaxf(CUFF-p.y,p.y-.012f)); *m=0; float d=smin(mitt(p),tube,.010f); return d; }
// how far from a line on the surface: the raised seam, a groove on both sides of it, stitches in the groove
static float seam(float e,float along){ float a=fabsf(e); float s=.0017f*expf(-a*a/(.0011f*.0011f))-.0009f*expf(-(a-.0030f)*(a-.0030f)/(.0010f*.0010f)); float st=.5f+.5f*cosf(along*6.2831853f/.0042f); s-=.0005f*expf(-(a-.0046f)*(a-.0046f)/(.0006f*.0006f))*(1-st)-.0004f*expf(-(a-.0046f)*(a-.0046f)/(.0006f*.0006f))*st; return s; }
static float zs(float y){ return -.0165f+.010f*ss(.05f,-.0f,y)-.004f*ss(.13f,.18f,y); }
// everything on it that is not flat. part 0 the mitt, 1 the thumb
static float relief(V p,int part,int*m,float*wear){ float an=atan2f(p.z,p.x),h=0; *m=0; *wear=0; V w=mul(p,38.f);
  h+=.0032f*fbm(add(w,v(3,1,4)),2); // stuffed by hand
  if(part==0){
    if(p.y>.006f){ h+=seam((p.z-zs(p.y))*.96f,p.x+p.y); }
    // folds where the hand closes and where the wrist bends
    float palm=ss(-.012f,-.040f,p.z); { V q=mul(p,95.f); float wob=fbm(v(q.x*.55f,q.y*.4f,q.z*.5f),3); float f=sinf((p.y*1.f+wob*.020f+.25f*p.x*p.x*8.f)*6.2831853f/.0135f); h-=.0016f*palm*powf(cl(f,0,1),3.f)*ss(.105f,.080f,p.y)*ss(.012f,.030f,p.y); }
    { float wob=fbm(mul(p,70.f),3); float f=sinf((p.y+wob*.022f)*6.2831853f/.0115f); float k=ss(.044f,.020f,p.y)*ss(.000f,.010f,p.y)*(1-palm*.4f); h-=.0013f*k*powf(cl(f*.5f+.5f,0,1),4.f); }
    // knuckles have hit something before
    float hit=ss(.140f,.170f,p.y)*ss(-.050f,-.010f,p.z); *wear=hit*(.35f+1.6f*cl(fbm(mul(p,130.f),4)+.10f,0,1));
    // the band around the wrist, and the end of it lying on top
    float s0=-.056f,s1=-.008f, in=fminf(p.y-s0,s1-p.y); if(in>-.004f){ float e=ss(-.0009f,.0011f,in); h=mixf(h,.0036f+.0010f*fbm(mul(p,60.f),2),e); if(in>0) *m=1; float d=fmodf(an-(1.05f)+12.566371f,6.2831853f), wide=1.30f, L=.047f*wide; float x=d/wide; if(d<wide){ float ex=fminf(fminf(d,wide-d)*.047f, fminf(p.y-(s0+.004f),(s1-.004f)-p.y)); float cr=.007f, dx=fminf(d,wide-d)*.047f, dy=fminf(p.y-(s0+.004f),(s1-.004f)-p.y); if(dx<cr&&dy<cr) ex=cr-sqrtf((cr-dx)*(cr-dx)+(cr-dy)*(cr-dy)); h+=.0026f*ss(-.0006f,.0010f,ex); float st=fabsf(ex-.0036f); h-=.0005f*expf(-st*st/(.0005f*.0005f))*(.5f+.5f*cosf((d*.047f+p.y)*6.2831853f/.0036f)); } (void)L; (void)x; }
    // the hem
    { float q=(p.y-(CUFF+.0042f))/.0042f; if(fabsf(q)<1.25f){ h=mixf(h,.0030f*sqrtf(cl(1-q*q,0,1)),ss(1.25f,1.0f,fabsf(q))); if(fabsf(q)<1.05f) *m=2; } }
    if(p.y<-.058f&&p.y>CUFF+.0095f){ h+=seam((p.y+.0665f)*1.f,an*.05f)*.55f; }
  } else { // the thumb: a seam along both sides
    float e=(p.x+.0600f)*.75f+(p.z+.040f)*.62f-(p.y-.07f)*-.02f; h+=seam(e*.98f,p.y)*.9f; *wear=.25f*cl(fbm(mul(p,130.f),4)+.05f,0,1); }
  return h; }
static float grain(V p){ float c=cells(mul(p,1.f/.00165f)); return -.00011f*expf(-c*c/.020f)+.00005f*(vn(mul(p,1600.f))-.5f); }
static float part(V p,int k,int fine){ int m; float w; float d=k?thumb(p):base(p,&m); if(d>.02f) return d; if(fine<0){ float h=.0032f*fbm(add(mul(p,38.f),v(3,1,4)),2); if(!k){ float in=fminf(p.y+.056f,-.008f-p.y); h=mixf(h,.0036f,ss(-.0009f,.0011f,in)); float q=(p.y-(CUFF+.0042f))/.0042f; if(fabsf(q)<1.25f) h=mixf(h,.0028f*sqrtf(cl(1-q*q,0,1)),ss(1.25f,1.0f,fabsf(q))); } return d-h; } float h=relief(p,k,&m,&w); if(fine&&m==0) h+=grain(p); return d-h; }
static float all_(V p,int fine){ return fminf(part(p,0,fine),part(p,1,fine)); }
static V grad(V p,int k,int fine,float e){ float a=part(add(p,v(e,-e,-e)),k,fine),b=part(add(p,v(-e,-e,e)),k,fine),c=part(add(p,v(-e,e,-e)),k,fine),d=part(add(p,v(e,e,e)),k,fine); return unit(v(a-b-c+d,-a-b+c+d,-a+b-c+d)); }
// a place on the skin: u around, w along. k 0 the mitt (inside of the hem, cuff, mitt, dome), 1 the thumb
#define IN_ .07f
#define UP_ .72f
static void ray(int k,float u,float w,V*o,V*d){ float a=u*6.2831853f; if(k==0){ const V C=v(0,.112f,-.004f); V side=v(cosf(a),0,sinf(a)); if(w<UP_){ float t=(w-IN_)/(UP_-IN_); float y=CUFF+t*(C.y-CUFF); *o=v(0,y,mixf(0,C.z,ss(.0f,1.f,t))); *d=side; } else { float f=(w-UP_)/(1-UP_)*1.5707963f; *o=C; *d=v(side.x*cosf(f),sinf(f),side.z*cosf(f)); } }
  else { V A=v(-.0165f,.0215f,-.0095f),B=v(-.0640f,.070f,-.0365f),E=v(-.0590f,.120f,-.0500f); float t=w<.70f?w/.70f:1; V q=add(add(mul(A,(1-t)*(1-t)),mul(B,2*t*(1-t))),mul(E,t*t)), T=unit(add(mul(sub(B,A),2*(1-t)),mul(sub(E,B),2*t))), X=unit(cross(T,v(0,0,1))), Y=cross(T,X); V s=add(mul(X,cosf(a)),mul(Y,sinf(a))); *o=q; if(w<.70f) *d=s; else { float f=(w-.70f)/.30f*1.5707963f; *d=add(mul(s,cosf(f)),mul(T,sinf(f))); } } }
static V skin(int k,float u,float w,int fine){ V o,d; if(k==0&&w<IN_){ /* the lining behind the hem */ float t=1-w/IN_; ray(0,u,IN_+1e-4f,&o,&d); float r=cuffr(CUFF,atan2f(d.z,d.x))-.0035f*ss(0,.15f,t)*1.6f; return add(v(0,CUFF+.0006f+.034f*t,0),mul(d,r-.0012f*t)); }
  ray(k,u,w,&o,&d); float t=.115f; for(int i=0;i<160;i++){ float q=part(add(o,mul(d,t)),k,fine); if(q<1e-6f) break; t-=q*.72f; if(t<0){t=0;break;} } return add(o,mul(d,t)); }
void mesh(int k,int nu,int nw,const float*ws,float*P,float*N){
 #pragma omp parallel for
  for(int j=0;j<=nw;j++) for(int i=0;i<=nu;i++){ float u=(i%nu)/(float)nu,w=ws[j]; V p=skin(k,u,w,-1),n; if(k==0&&w<IN_-1e-4f){ V o,d; ray(0,u,IN_+1e-4f,&o,&d); n=mul(d,-1); } else n=grad(p,k,-1,.0026f); float*q=P+(j*(nu+1)+i)*3; q[0]=p.x;q[1]=p.y;q[2]=p.z; q=N+(j*(nu+1)+i)*3; q[0]=n.x;q[1]=n.y;q[2]=n.z; } }
static float occl(V p,V n,int seed){ float s=0; V x=unit(fabsf(n.y)<.9f?cross(n,v(0,1,0)):cross(n,v(1,0,0))),y=cross(n,x); const int R=28; for(int i=0;i<R;i++){ float a=(i+.5f)/R,f=6.2831853f*fmodf(i*.618034f+seed*.0137f,1.f),st=sqrtf(a),ct=sqrtf(1-a); V d=add(add(mul(x,cosf(f)*st),mul(y,sinf(f)*st)),mul(n,ct)); float t=.0012f,o=1; for(int j=0;j<16&&t<.07f;j++){ float q=all_(add(p,mul(d,t)),0); o=fminf(o,cl(9.f*q/t,0,1)); if(o<.02f) break; t+=fmaxf(q,.0011f); } s+=o; } return s/R; }
// the pictures: place, the finely worked normal, how much light gets there, what it is and how worn
void bake(int k,int w,int h,int pad,float*P,float*N,float*A,float*W,unsigned char*M,int ao){
 #pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<h;j++) for(int i=0;i<w;i++){ float u=(i+.5f-pad)/(w-2*pad),t=(j+.5f)/h; int o=j*w+i,m=0; float we=0; V p=skin(k,u,t,0),n; if(k==0&&t<IN_){ V a,d; ray(0,u,IN_+1e-4f,&a,&d); n=mul(d,-1); m=3; A[o]=.35f*ss(0,IN_,t)+.05f; } else { n=grad(p,k,1,.00022f); relief(p,k,&m,&we); A[o]=ao?occl(add(p,mul(grad(p,k,0,.002f),.0008f)),grad(p,k,0,.0015f),i*7+j*13):1; } P[o*3]=p.x;P[o*3+1]=p.y;P[o*3+2]=p.z;N[o*3]=n.x;N[o*3+1]=n.y;N[o*3+2]=n.z;W[o]=we;M[o]=m; } }
// a look at it
void look(int W_,int H_,float*cam,float*out){ V e=v(cam[0],cam[1],cam[2]),at=v(cam[3],cam[4],cam[5]),f=unit(sub(at,e)),r=unit(cross(f,v(0,1,0))),u=cross(r,f); float z=cam[6];
 #pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<H_;j++) for(int i=0;i<W_;i++){ float x=(i+.5f-W_*.5f)/H_*z,y=(H_*.5f-j-.5f)/H_*z; V d=unit(add(f,add(mul(r,x),mul(u,y)))); float t=0; int hit=0; for(int s=0;s<140;s++){ float q=all_(add(e,mul(d,t)),0); if(q<.00006f){hit=1;break;} t+=q*.75f; if(t>2) break; } float*o=out+(j*W_+i)*3; if(!hit){o[0]=o[1]=o[2]=.045f;continue;} V p=add(e,mul(d,t)); int k=part(p,1,0)<part(p,0,0); V n=grad(p,k,1,.0003f),ng=grad(p,k,0,.002f); int m; float w; relief(p,k,&m,&w); float a=occl(add(p,mul(ng,.0008f)),ng,i+j*3); V c=m==1?v(.72f,.70f,.66f):m==2?v(.03f,.03f,.03f):v(.50f,.020f,.016f); V col=mul(c,.22f*a*(.6f+.4f*n.y)); static const float L[4][3]={{.35f,.85f,.40f},{-.55f,.75f,.35f},{.1f,.8f,-.6f},{-.2f,.55f,.85f}}; for(int l=0;l<4;l++){ V q=unit(v(L[l][0],L[l][1],L[l][2])); float nl=cl(dot(n,q),0,1),sh=1,tt=.003f; for(int s=0;s<20&&tt<.2f;s++){ float g=all_(add(p,mul(q,tt)),0); sh=fminf(sh,cl(14*g/tt,0,1)); tt+=fmaxf(g,.002f); } V hh=unit(sub(q,d)); float sp=powf(cl(dot(n,hh),0,1),m==0?140:20)*(m==0?1.6f:.05f); col=add(col,mul(c,nl*sh*.55f)); col=add(col,mul(v(1,1,1),sp*sh*nl)); } o[0]=col.x;o[1]=col.y;o[2]=col.z; } }
