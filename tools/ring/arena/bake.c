// light for the ring hall: every point asks the lamps and then, a few times over, everything that is lit around it (Embree does the ray work)
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
typedef void*H; H rtcNewDevice(const char*); H rtcNewScene(H); H rtcNewGeometry(H,int); void rtcSetSharedGeometryBuffer(H,int,unsigned,int,const void*,size_t,size_t,size_t); void rtcCommitGeometry(H); unsigned rtcAttachGeometry(H,H); void rtcCommitScene(H); void rtcSetSceneFlags(H,int); void rtcSetGeometryBuildQuality(H,int);
typedef struct __attribute__((aligned(16))){float ox,oy,oz,tn,dx,dy,dz,tm,tf;unsigned mask,id,flags;} Ray; typedef struct __attribute__((aligned(16))){float nx,ny,nz,u,v;unsigned prim,geom,inst[6];} Hit; typedef struct __attribute__((aligned(16))){Ray r;Hit h;} RH; void rtcIntersect1(H,RH*,void*); void rtcOccluded1(H,Ray*,void*);
static H S; static const unsigned*T;
void init(long nv,const float*v,long nt,const unsigned*t){ H d=rtcNewDevice(0); S=rtcNewScene(d); rtcSetSceneFlags(S,4); H g=rtcNewGeometry(d,0); rtcSetSharedGeometryBuffer(g,1,0,0x9003,v,0,12,nv); rtcSetSharedGeometryBuffer(g,0,0,0x5003,t,0,12,nt); rtcSetGeometryBuildQuality(g,2); rtcCommitGeometry(g); rtcAttachGeometry(S,g); rtcCommitScene(S); T=t; }
static inline uint32_t rnd(uint32_t*s){ uint32_t x=*s; x^=x<<13; x^=x>>17; x^=x<<5; return *s=x; } static inline float rf(uint32_t*s){ return (rnd(s)>>8)*(1.f/16777216.f); }
static inline int occ(const float*p,const float*d,float tf){ Ray r={p[0],p[1],p[2],1e-3f,d[0],d[1],d[2],0,tf,0xffffffff,0,0}; rtcOccluded1(S,&r,0); return r.tf<0; }
// lamps: place, direction, radius, how narrow, colour. two: 1 for sheets that are lit from both sides
void direct(long n,const float*P,const float*N,int nl,const float*L,int ns,float eps,float*O){
#pragma omp parallel for schedule(dynamic,512)
 for(long i=0;i<n;i++){ uint32_t s=(uint32_t)(i*2654435761u)^0x9e3779b9u; if(!s)s=1; for(int k=0;k<4;k++)rnd(&s); const float*p=P+i*3,*m=N+i*3; float*o=O+i*3; o[0]=o[1]=o[2]=0; float q[3]={p[0]+m[0]*eps,p[1]+m[1]*eps,p[2]+m[2]*eps};
  for(int l=0;l<nl;l++){ const float*a=L+l*12; float E=0; for(int j=0;j<ns;j++){ float u=rf(&s)*6.2831853f,r=sqrtf((j+rf(&s))/ns)*a[6]; float A[3]={fabsf(a[4])<.9f?0:1,fabsf(a[4])<.9f?1:0,0},X[3]={A[1]*a[5]-A[2]*a[4],A[2]*a[3]-A[0]*a[5],A[0]*a[4]-A[1]*a[3]}; float w=1/sqrtf(X[0]*X[0]+X[1]*X[1]+X[2]*X[2]); X[0]*=w;X[1]*=w;X[2]*=w; float Y[3]={a[4]*X[2]-a[5]*X[1],a[5]*X[0]-a[3]*X[2],a[3]*X[1]-a[4]*X[0]}; float cu=cosf(u)*r,sv=sinf(u)*r; float d[3]={a[0]+X[0]*cu+Y[0]*sv-q[0],a[1]+X[1]*cu+Y[1]*sv-q[1],a[2]+X[2]*cu+Y[2]*sv-q[2]}; float r2=d[0]*d[0]+d[1]*d[1]+d[2]*d[2],k=1/sqrtf(r2); d[0]*=k;d[1]*=k;d[2]*=k; float cr=d[0]*m[0]+d[1]*m[1]+d[2]*m[2]; if(cr<=0) continue; float cl=-(d[0]*a[3]+d[1]*a[4]+d[2]*a[5]); if(cl<=0) continue; float f=powf(cl,a[7]); f=.93f*f+.07f*cl; if(occ(q,d,1/k-.03f)) continue; E+=f*cr/r2; } E/=ns; o[0]+=E*a[8]; o[1]+=E*a[9]; o[2]+=E*a[10]; } } }
void gather(long n,const float*P,const float*N,int nr,const float*B,float eps,float*O){
#pragma omp parallel for schedule(dynamic,256)
 for(long i=0;i<n;i++){ uint32_t s=(uint32_t)(i*2246822519u)^0x85ebca6bu; if(!s)s=1; for(int k=0;k<4;k++)rnd(&s); const float*p=P+i*3,*m=N+i*3; float t[3],b[3]; if(fabsf(m[0])>.6f){ t[0]=-m[2];t[1]=0;t[2]=m[0]; } else { t[0]=0;t[1]=m[2];t[2]=-m[1]; } float w=1/sqrtf(t[0]*t[0]+t[1]*t[1]+t[2]*t[2]); t[0]*=w;t[1]*=w;t[2]*=w; b[0]=m[1]*t[2]-m[2]*t[1]; b[1]=m[2]*t[0]-m[0]*t[2]; b[2]=m[0]*t[1]-m[1]*t[0];
  float e[3]={0,0,0}; int g=(int)sqrtf((float)nr),M=g*g; for(int j=0;j<M;j++){ float u=((j%g)+rf(&s))/g,v=((j/g)+rf(&s))/g; float r=sqrtf(u),ph=6.2831853f*v,x=r*cosf(ph),y=r*sinf(ph),z=sqrtf(fmaxf(0,1-u)); RH q; memset(&q,0,sizeof q); q.r.ox=p[0]+m[0]*eps;q.r.oy=p[1]+m[1]*eps;q.r.oz=p[2]+m[2]*eps;q.r.tn=1e-3f;q.r.dx=t[0]*x+b[0]*y+m[0]*z;q.r.dy=t[1]*x+b[1]*y+m[1]*z;q.r.dz=t[2]*x+b[2]*y+m[2]*z;q.r.tf=1e3f;q.r.mask=0xffffffff;q.h.geom=q.h.prim=0xffffffff; rtcIntersect1(S,&q,0); if(q.h.geom==0xffffffff) continue; const unsigned*k=T+q.h.prim*3; float a1=q.h.u,a2=q.h.v,a0=1-a1-a2; for(int c=0;c<3;c++) e[c]+=B[k[0]*3+c]*a0+B[k[1]*3+c]*a1+B[k[2]*3+c]*a2; }
  for(int c=0;c<3;c++) O[i*3+c]=e[c]/M; } }
