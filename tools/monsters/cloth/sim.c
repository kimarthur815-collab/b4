// a sheet over a moving body: position based, small steps. x forward, y up, metres
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float f; typedef struct{ f x,y,z; } v3;
static int N,NC; static v3 *P,*O,*V; static f *W,*FO,*ST; static int *CA,*CB; static f *CL,*CK; static f *SD; static int G[3]; static f SO[3],SH;
void setup(int n,const f*p,const f*w,const f*fo,int nc,const int*ca,const int*cb,const f*cl,const f*ck,const f*sd,const int*g,const f*so,f sh,const f*st){ ST=malloc(n*4);memcpy(ST,st,n*4); N=n;NC=nc; P=malloc(n*sizeof(v3));O=malloc(n*sizeof(v3));V=calloc(n,sizeof(v3));W=malloc(n*4);FO=malloc(n*4);CA=malloc(nc*4);CB=malloc(nc*4);CL=malloc(nc*4);CK=malloc(nc*4); memcpy(P,p,n*12);memcpy(O,p,n*12);memcpy(W,w,n*4);memcpy(FO,fo,n*4);memcpy(CA,ca,nc*4);memcpy(CB,cb,nc*4);memcpy(CL,cl,nc*4);memcpy(CK,ck,nc*4); size_t s=(size_t)g[0]*g[1]*g[2]; SD=malloc(s*4);memcpy(SD,sd,s*4);memcpy(G,g,12);memcpy(SO,so,12);SH=sh; }
static int NP=0; static int*PI_; static f*PL,PK; void pins(int n,const int*i,const f*l,f k){ NP=n; PI_=malloc(n*4);memcpy(PI_,i,n*4);PL=malloc(n*12);memcpy(PL,l,n*12);PK=k; }
void get(f*p){ memcpy(p,P,N*12); } void getv(f*p){ memcpy(p,V,N*12); } void put(const f*p,const f*v){ memcpy(P,p,N*12);memcpy(O,p,N*12);memcpy(V,v,N*12); }
static inline f sdf(f x,f y,f z,v3*g){ f a=(x-SO[0])/SH,b=(y-SO[1])/SH,c=(z-SO[2])/SH; int i=floorf(a),j=floorf(b),k=floorf(c); if(i<0||j<0||k<0||i>=G[0]-1||j>=G[1]-1||k>=G[2]-1) return 9; a-=i;b-=j;c-=k;
#define S(x,y,z) SD[((size_t)(i+x)*G[1]+(j+y))*G[2]+(k+z)]
 f s000=S(0,0,0),s001=S(0,0,1),s010=S(0,1,0),s011=S(0,1,1),s100=S(1,0,0),s101=S(1,0,1),s110=S(1,1,0),s111=S(1,1,1); f x00=s000+(s100-s000)*a,x01=s001+(s101-s001)*a,x10=s010+(s110-s010)*a,x11=s011+(s111-s011)*a; f y0=x00+(x10-x00)*b,y1=x01+(x11-x01)*b; g->x=((s100-s000)*(1-b)*(1-c)+(s110-s010)*b*(1-c)+(s101-s001)*(1-b)*c+(s111-s011)*b*c)/SH; g->y=((x10-x00)*(1-c)+(x11-x01)*c)/SH; g->z=(y1-y0)/SH; return y0+(y1-y0)*c; }
// caps: n*8 (ax ay az ar bx by bz br) at the start and at the end of the frame; head: 12 numbers (3x4, head space -> room) twice
void frame(f dt,int sub,int nc,const f*c0,const f*c1,const f*h0,const f*h1,f floorv,f suck,f range,f drag,f mu,f thick,const f*mouth){
 f h=dt/sub; for(int s=0;s<sub;s++){ f u=(s+1.f)/sub,u0=(f)s/sub; f H[12],H0[12]; for(int k=0;k<12;k++){ H[k]=h0[k]*(1-u)+h1[k]*u; H0[k]=h0[k]*(1-u0)+h1[k]*u0; }
  f dk=expf(-drag*h);
  for(int i=0;i<N;i++){ if(W[i]<=0) continue; V[i].y-=9.8f*h; V[i].x*=dk;V[i].y*=dk;V[i].z*=dk;
   if(suck!=0){ // breath: the sheet is drawn to the face, most of all into the mouth
    f dx=P[i].x-H[3],dy=P[i].y-H[7],dz=P[i].z-H[11]; f lx=H[0]*dx+H[4]*dy+H[8]*dz,ly=H[1]*dx+H[5]*dy+H[9]*dz,lz=H[2]*dx+H[6]*dy+H[10]*dz; v3 g; f d=sdf(lx,ly,lz,&g); if(d<range&&lx>0.f){ f mx=lx-mouth[0],my=ly-mouth[1],mz=lz-mouth[2]; f md=sqrtf(mx*mx+my*my+mz*mz)+1e-6f; f a=suck*(1-d/range); f gx=-g.x*a,gy=-g.y*a,gz=-g.z*a; if(md<.085f){ f q=suck*2.6f*(1-md/.085f); gx-=mx/md*q;gy-=my/md*q;gz-=mz/md*q; } V[i].x+=(H[0]*gx+H[1]*gy+H[2]*gz)*h;V[i].y+=(H[4]*gx+H[5]*gy+H[6]*gz)*h;V[i].z+=(H[8]*gx+H[9]*gy+H[10]*gz)*h; } }
   O[i]=P[i]; P[i].x+=V[i].x*h;P[i].y+=V[i].y*h;P[i].z+=V[i].z*h; }
  for(int k=0;k<NC;k++){ int a=CA[k],b=CB[k]; f w=W[a]+W[b]; f dx=P[a].x-P[b].x,dy=P[a].y-P[b].y,dz=P[a].z-P[b].z; f l=sqrtf(dx*dx+dy*dy+dz*dz)+1e-9f; f C=l-CL[k]; f t=-C/(w*(1.f+CK[k]))/l; dx*=t;dy*=t;dz*=t; P[a].x+=dx*W[a];P[a].y+=dy*W[a];P[a].z+=dz*W[a];P[b].x-=dx*W[b];P[b].y-=dy*W[b];P[b].z-=dz*W[b]; }
  for(int k=0;k<NP;k++){ int i=PI_[k]; f*l=PL+3*k; P[i].x+=(H[0]*l[0]+H[1]*l[1]+H[2]*l[2]+H[3]-P[i].x)*PK; P[i].y+=(H[4]*l[0]+H[5]*l[1]+H[6]*l[2]+H[7]-P[i].y)*PK; P[i].z+=(H[8]*l[0]+H[9]*l[1]+H[10]*l[2]+H[11]-P[i].z)*PK; }
  for(int i=0;i<N;i++){ v3 p=P[i]; f vx=0,vy=0,vz=0; int hit=0; v3 n={0,1,0};
   for(int k=0;k<nc;k++){ const f*a=c0+8*k,*b=c1+8*k; f c[8]; for(int q=0;q<8;q++) c[q]=a[q]*(1-u)+b[q]*u; f ex=c[4]-c[0],ey=c[5]-c[1],ez=c[6]-c[2],L=ex*ex+ey*ey+ez*ez+1e-9f; f t=((p.x-c[0])*ex+(p.y-c[1])*ey+(p.z-c[2])*ez)/L; t=t<0?0:t>1?1:t; f r=c[3]+(c[7]-c[3])*t+thick; f dx=p.x-c[0]-ex*t,dy=p.y-c[1]-ey*t,dz=p.z-c[2]-ez*t,d2=dx*dx+dy*dy+dz*dz; if(d2<r*r){ f d=sqrtf(d2)+1e-9f,m=(r-d)/d; p.x+=dx*m;p.y+=dy*m;p.z+=dz*m; n.x=dx/d;n.y=dy/d;n.z=dz/d; f k0=(1-t)/sub,k1=t/sub; vx=(b[0]-a[0])*k0+(b[4]-a[4])*k1; vy=(b[1]-a[1])*k0+(b[5]-a[5])*k1; vz=(b[2]-a[2])*k0+(b[6]-a[6])*k1; hit=1; } }
   { f dx=p.x-H[3],dy=p.y-H[7],dz=p.z-H[11]; if(dx*dx+dy*dy+dz*dz<.12f){ f lx=H[0]*dx+H[4]*dy+H[8]*dz,ly=H[1]*dx+H[5]*dy+H[9]*dz,lz=H[2]*dx+H[6]*dy+H[10]*dz; v3 g; f d=sdf(lx,ly,lz,&g); if(d<thick){ f l=sqrtf(g.x*g.x+g.y*g.y+g.z*g.z)+1e-6f; f m=(thick-d); if(m>.02f) m=.02f; g.x/=l;g.y/=l;g.z/=l; f gx=H[0]*g.x+H[1]*g.y+H[2]*g.z,gy=H[4]*g.x+H[5]*g.y+H[6]*g.z,gz=H[8]*g.x+H[9]*g.y+H[10]*g.z; p.x+=gx*m;p.y+=gy*m;p.z+=gz*m; n.x=gx;n.y=gy;n.z=gz; vx=(H[0]-H0[0])*lx+(H[1]-H0[1])*ly+(H[2]-H0[2])*lz+H[3]-H0[3]; vy=(H[4]-H0[4])*lx+(H[5]-H0[5])*ly+(H[6]-H0[6])*lz+H[7]-H0[7]; vz=(H[8]-H0[8])*lx+(H[9]-H0[9])*ly+(H[10]-H0[10])*lz+H[11]-H0[11]; hit=2; } } }
   f m=hit==2?mu+(1.f-mu)*ST[i]:mu; if(p.y<FO[i]){ p.y=FO[i]; n.x=0;n.y=1;n.z=0; vx=floorv*h;vy=0;vz=0; hit=1; m=.10f; }
   if(hit){ f dx=p.x-O[i].x-vx,dy=p.y-O[i].y-vy,dz=p.z-O[i].z-vz; f q=dx*n.x+dy*n.y+dz*n.z; dx-=n.x*q;dy-=n.y*q;dz-=n.z*q; p.x-=dx*m;p.y-=dy*m;p.z-=dz*m; }
   P[i]=p; f ih=1/h; V[i].x=(p.x-O[i].x)*ih;V[i].y=(p.y-O[i].y)*ih;V[i].z=(p.z-O[i].z)*ih; f v=sqrtf(V[i].x*V[i].x+V[i].y*V[i].y+V[i].z*V[i].z); if(v>9){ v=9/v; V[i].x*=v;V[i].y*=v;V[i].z*=v; } } } }
