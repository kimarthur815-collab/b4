#include "eng.h"
#include SCENE
#ifndef FRAC
#define FRAC(p) 0.f
#endif
// W H px-per-metre cx cy yaw pitch lightx lighty lightz out
int main(int n,char**a){ int W=atoi(a[1]),H=atoi(a[2]); float k=atof(a[3]),cx=atof(a[4]),cy=atof(a[5]),yaw=atof(a[6]),pit=atof(a[7]); V L=nrm(v(atof(a[8]),atof(a[9]),atof(a[10]))); setup(); V F=rx(v(0,0,-1),0); F=ry(rx(v(0,0,-1),-pit),yaw); V X=ry(v(1,0,0),yaw), U=crs(X,F); L=add(add(mul(X,L.x),mul(U,L.y)),mul(F,-L.z)); float*O=calloc((size_t)W*H*8,4);
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<H;y++) for(int x=0;x<W;x++){ float sx=(x+.5f-W*.5f)/k+cx, sy=(H*.5f-y-.5f)/k+cy; V o=add(add(mul(X,sx),mul(U,sy)),mul(F,-9)); float t=0; R q={0,0}; int hit=0; for(int i=0;i<220&&t<18;i++){ q=map(add(o,mul(F,t))); if(q.d<.0005f){ hit=1; break; } t+=q.d*STEP; } if(!hit) continue; V p=add(o,mul(F,t)); const float e=.0012f; V nn=nrm(v(map(add(p,v(e,0,0))).d-map(sub(p,v(e,0,0))).d,map(add(p,v(0,e,0))).d-map(sub(p,v(0,e,0))).d,map(add(p,v(0,0,e))).d-map(sub(p,v(0,0,e))).d));
   float ao=0,w=1; for(int i=1;i<=6;i++){ float h=.022f*i*i*.55f+.01f; ao+=(h-map(add(p,mul(nn,h))).d)*w; w*=.72f; } ao=cl(1-1.9f*ao,0,1); float sh=1,s=.02f; for(int i=0;i<40&&s<3.2f;i++){ float d=map(add(add(p,mul(nn,.006f)),mul(L,s))).d; sh=mn(sh,7*d/s); if(sh<.01f) break; s+=cl(d,.012f,.16f); } sh=cl(sh,0,1); float*c=O+((size_t)y*W+x)*8; c[0]=q.m+FRAC(p); c[1]=dot(nn,X); c[2]=dot(nn,U); c[3]=-dot(nn,F); c[4]=ao; c[5]=mx(dot(nn,L),0)*sh; c[6]=t; c[7]=p.y; }
 FILE*f=fopen(a[11],"wb"); fwrite(O,4,(size_t)W*H*8,f); fclose(f); return 0; }
