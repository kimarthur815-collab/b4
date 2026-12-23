// light for a closed room: every point asks the lamps and the lit surfaces around it (Embree does the ray work)
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
typedef void*H; H rtcNewDevice(const char*); H rtcNewScene(H); H rtcNewGeometry(H,int); void rtcSetSharedGeometryBuffer(H,int,unsigned,int,const void*,size_t,size_t,size_t); void rtcCommitGeometry(H); unsigned rtcAttachGeometry(H,H); void rtcCommitScene(H); void rtcSetSceneFlags(H,int); void rtcSetGeometryBuildQuality(H,int);
typedef struct __attribute__((aligned(16))){float ox,oy,oz,tn,dx,dy,dz,tm,tf;unsigned mask,id,flags;} Ray; typedef struct __attribute__((aligned(16))){float nx,ny,nz,u,v;unsigned prim,geom,inst[6];} Hit; typedef struct __attribute__((aligned(16))){Ray r;Hit h;} RH; void rtcIntersect1(H,RH*,void*); void rtcOccluded1(H,Ray*,void*);
static H S; static const float*V; static const unsigned*T; static long NT;
void init(long nv,const float*v,long nt,const unsigned*t){ H d=rtcNewDevice(0); S=rtcNewScene(d); rtcSetSceneFlags(S,4); H g=rtcNewGeometry(d,0); rtcSetSharedGeometryBuffer(g,1,0,0x9003,v,0,12,nv); rtcSetSharedGeometryBuffer(g,0,0,0x5003,t,0,12,nt); rtcSetGeometryBuildQuality(g,2); rtcCommitGeometry(g); rtcAttachGeometry(S,g); rtcCommitScene(S); V=v;T=t;NT=nt; }
static inline uint32_t rnd(uint32_t*s){ uint32_t x=*s; x^=x<<13; x^=x>>17; x^=x<<5; return *s=x; } static inline float rf(uint32_t*s){ return (rnd(s)>>8)*(1.f/16777216.f); }
static inline int occ(const float*p,const float*d,float tn,float tf){ Ray r={p[0],p[1],p[2],tn,d[0],d[1],d[2],0,tf,0xffffffff,0,0}; rtcOccluded1(S,&r,0); return r.tf<0; }
// lights: kind(0 tube,1 panel) p(3) a(3) b(3) rgb(3) radius group cull  => 16 floats. tube: from p to p+a. panel: p + s a + t b, shines along a x b
void direct(long n,const float*P,const float*N,int nl,const float*L,int ns,float eps,float*O){
#pragma omp parallel for schedule(dynamic,2048)
 for(long i=0;i<n;i++){ uint32_t s=(uint32_t)(i*2654435761u)^0x9e3779b9u; if(!s)s=1; for(int k=0;k<4;k++)rnd(&s); const float*p=P+i*3,*m=N+i*3; float*o=O+i*4; o[0]=o[1]=o[2]=o[3]=0; float q[3]={p[0]+m[0]*eps,p[1]+m[1]*eps,p[2]+m[2]*eps};
  for(int l=0;l<nl;l++){ const float*a=L+l*16; int kind=(int)a[0]; const float*lp=a+1,*la=a+4,*lb=a+7,*c=a+10; float rad=a[13]; int grp=(int)a[14]; float cx=lp[0]+la[0]*.5f+lb[0]*.5f*kind-q[0],cy=lp[1]+la[1]*.5f+lb[1]*.5f*kind-q[1],cz=lp[2]+la[2]*.5f+lb[2]*.5f*kind-q[2]; float d2=cx*cx+cy*cy+cz*cz; float len=sqrtf(la[0]*la[0]+la[1]*la[1]+la[2]*la[2]); 
   float hs=m[0]*cx+m[1]*cy+m[2]*cz; float ext=len*.5f+(kind?sqrtf(lb[0]*lb[0]+lb[1]*lb[1]+lb[2]*lb[2])*.5f:0); if(hs<-ext) continue; float lum=c[0]*.3f+c[1]*.6f+c[2]*.1f; float ar=kind?len*sqrtf(lb[0]*lb[0]+lb[1]*lb[1]+lb[2]*lb[2]):len*2*rad; float est=lum*ar/fmaxf(d2,.05f); if(est<a[15]) continue; int M=ns; if(est<a[15]*12) M=ns/2>4?ns/2:4; if(d2<9*ext*ext) M=ns*2;
   float nx=0,ny=0,nz=0; if(kind){ nx=la[1]*lb[2]-la[2]*lb[1]; ny=la[2]*lb[0]-la[0]*lb[2]; nz=la[0]*lb[1]-la[1]*lb[0]; float w=1/sqrtf(nx*nx+ny*ny+nz*nz); nx*=w;ny*=w;nz*=w; }
   float E=0; int g=1; if(kind){ g=(int)ceilf(sqrtf((float)M)); M=g*g; } for(int j=0;j<M;j++){ float x,y,z,f; if(kind){ float u=((j%g)+rf(&s))/g,v=((j/g)+rf(&s))/g; x=lp[0]+la[0]*u+lb[0]*v-q[0]; y=lp[1]+la[1]*u+lb[1]*v-q[1]; z=lp[2]+la[2]*u+lb[2]*v-q[2]; } else { float u=(j+rf(&s))/M; x=lp[0]+la[0]*u-q[0]+(rf(&s)-.5f)*1.6f*rad; y=lp[1]+la[1]*u-q[1]+(rf(&s)-.5f)*1.6f*rad; z=lp[2]+la[2]*u-q[2]+(rf(&s)-.5f)*1.6f*rad; }
     float r2=x*x+y*y+z*z,r=sqrtf(r2),i1=1/r; float dir[3]={x*i1,y*i1,z*i1}; float cr=dir[0]*m[0]+dir[1]*m[1]+dir[2]*m[2]; if(cr<=0) continue; if(kind){ float cl=-(dir[0]*nx+dir[1]*ny+dir[2]*nz); if(cl<=0) continue; f=cl*ar; } else { float ca=(dir[0]*la[0]+dir[1]*la[1]+dir[2]*la[2])/len; f=sqrtf(fmaxf(0,1-ca*ca))*len*2*rad; }
     if(occ(q,dir,1e-4f,r-(kind?.004f:rad*1.7f))) continue; E+=f*cr/fmaxf(r2,1e-4f); } E/=M; if(E>0){ if(grp) o[3]+=E*lum; else { o[0]+=E*c[0]; o[1]+=E*c[1]; o[2]+=E*c[2]; } } } } }
// what the lit surfaces send back; B: radiosity/pi per corner (4), back: hits from behind count as covered
void gather(long n,const float*P,const float*N,int nr,const float*B,float eps,float maxt,float*O,float*bad){
#pragma omp parallel for schedule(dynamic,512)
 for(long i=0;i<n;i++){ uint32_t s=(uint32_t)(i*2246822519u)^0x85ebca6bu; if(!s)s=1; for(int k=0;k<4;k++)rnd(&s); const float*p=P+i*3,*m=N+i*3; float t[3],b[3]; if(fabsf(m[0])>.6f){ t[0]=-m[2];t[1]=0;t[2]=m[0]; } else { t[0]=0;t[1]=m[2];t[2]=-m[1]; } float w=1/sqrtf(t[0]*t[0]+t[1]*t[1]+t[2]*t[2]); t[0]*=w;t[1]*=w;t[2]*=w; b[0]=m[1]*t[2]-m[2]*t[1]; b[1]=m[2]*t[0]-m[0]*t[2]; b[2]=m[0]*t[1]-m[1]*t[0];
  float e[4]={0,0,0,0}; int nb=0; int g=(int)sqrtf((float)nr); int M=g*g; for(int j=0;j<M;j++){ float u=((j%g)+rf(&s))/g,v=((j/g)+rf(&s))/g; float r=sqrtf(u),ph=6.2831853f*v,x=r*cosf(ph),y=r*sinf(ph),z=sqrtf(fmaxf(0,1-u)); RH q; q.r.ox=p[0]+m[0]*eps;q.r.oy=p[1]+m[1]*eps;q.r.oz=p[2]+m[2]*eps;q.r.tn=1e-4f;q.r.dx=t[0]*x+b[0]*y+m[0]*z;q.r.dy=t[1]*x+b[1]*y+m[1]*z;q.r.dz=t[2]*x+b[2]*y+m[2]*z;q.r.tm=0;q.r.tf=maxt;q.r.mask=0xffffffff;q.r.id=0;q.r.flags=0;q.h.geom=q.h.prim=0xffffffff;q.h.inst[0]=0xffffffff; rtcIntersect1(S,&q,0); if(q.h.geom==0xffffffff) continue; if(q.h.nx*q.r.dx+q.h.ny*q.r.dy+q.h.nz*q.r.dz>0){ nb++; continue; } const unsigned*k=T+q.h.prim*3; float a1=q.h.u,a2=q.h.v,a0=1-a1-a2; for(int c=0;c<4;c++) e[c]+=B[k[0]*4+c]*a0+B[k[1]*4+c]*a1+B[k[2]*4+c]*a2; }
  for(int c=0;c<4;c++) O[i*4+c]=e[c]*3.14159265f/M; if(bad) bad[i]=(float)nb/M; } }
void cast(long n,const float*P,const float*D,float*O){ // t, prim, u, v, side
#pragma omp parallel for schedule(dynamic,2048)
 for(long i=0;i<n;i++){ RH q; memset(&q,0,sizeof q); q.r.ox=P[i*3];q.r.oy=P[i*3+1];q.r.oz=P[i*3+2];q.r.tn=1e-3f;q.r.dx=D[i*3];q.r.dy=D[i*3+1];q.r.dz=D[i*3+2];q.r.tf=1e3f;q.r.mask=0xffffffff;q.h.geom=q.h.prim=0xffffffff; rtcIntersect1(S,&q,0); float*o=O+i*5; if(q.h.geom==0xffffffff){ o[0]=1e3f;o[1]=-1;o[2]=o[3]=o[4]=0; } else { o[0]=q.r.tf;o[1]=(float)q.h.prim;o[2]=q.h.u;o[3]=q.h.v;o[4]=q.h.nx*q.r.dx+q.h.ny*q.r.dy+q.h.nz*q.r.dz<0?1:-1; } } }
