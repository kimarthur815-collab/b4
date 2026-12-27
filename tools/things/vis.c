// vis: which triangles of a thing can be seen at all from outside. reads n (points) and t (triangles), 3 floats a point, 3 ints a triangle; writes for every triangle in how many views it was seen, first in all of them, then only in those of somebody who stands further away; and how many points it would fill there, and how many of them are really seen. gcc -O3 -march=native -ffast-math vis.c -o vis -lm. -DQUICK -DR=640: fewer views, enough to tell what is hardly ever seen
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#ifndef R
#define R 1300
#endif
static float Z[R*R]; typedef struct{float x,y,z;} V;
int main(int c,char**v){ FILE*f=fopen(v[1],"rb"); int n,t; fread(&n,4,1,f); fread(&t,4,1,f); V*P=malloc(n*sizeof(V)); int*T=malloc(t*12); fread(P,12,n,f); fread(T,12,t,f); fclose(f); int*A=calloc(t,4),*B=calloc(t,4),*C=calloc(t,4),*S=calloc(t,4); float m[3]={0},r=0; float lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9}; for(int i=0;i<t*3;i++){ float*p=(float*)&P[T[i]]; for(int k=0;k<3;k++){ if(p[k]<lo[k]) lo[k]=p[k]; if(p[k]>hi[k]) hi[k]=p[k]; } } for(int k=0;k<3;k++) m[k]=(lo[k]+hi[k])/2; for(int i=0;i<t*3;i++){ float*p=(float*)&P[T[i]],d=0; for(int k=0;k<3;k++) d+=(p[k]-m[k])*(p[k]-m[k]); if(d>r) r=d; } r=sqrtf(r)*1.01f; float s=R/(2*r);
 
#ifdef QUICK
 float el[]={-12,-3,3,9,18,34};
#else
 float el[]={-20,-12,-6,-2,1,4,8,13,20,30,42,56,72,89};
#endif
 int ne=sizeof el/4; V*Q=malloc(n*sizeof(V));
 for(int e=0;e<ne;e++) for(int a=0;a<(el[e]>80?1:72);a++){ float E=el[e]*M_PI/180, g=(a*5+e*1.7)*M_PI/180, F[3]={cosf(E)*sinf(g),sinf(E),cosf(E)*cosf(g)}, X[3]={cosf(g),0,-sinf(g)}, U[3]={F[1]*X[2]-F[2]*X[1],F[2]*X[0]-F[0]*X[2],F[0]*X[1]-F[1]*X[0]}; int far_=el[e]>-16&&el[e]<50;
  for(int i=0;i<n;i++){ float d[3]={P[i].x-m[0],P[i].y-m[1],P[i].z-m[2]}; Q[i].x=(d[0]*X[0]+d[1]*X[1]+d[2]*X[2]+r)*s; Q[i].y=(d[0]*U[0]+d[1]*U[1]+d[2]*U[2]+r)*s; Q[i].z=d[0]*F[0]+d[1]*F[1]+d[2]*F[2]; }
  for(int i=0;i<R*R;i++) Z[i]=-1e9f; for(int pass=0;pass<2;pass++) for(int i=0;i<t;i++){ V p=Q[T[i*3]],q=Q[T[i*3+1]],w=Q[T[i*3+2]]; float ar=(q.x-p.x)*(w.y-p.y)-(q.y-p.y)*(w.x-p.x); if(fabsf(ar)<1e-7f) continue; float ia=1/ar; int x0=fmaxf(0,floorf(fminf(p.x,fminf(q.x,w.x)))),x1=fminf(R-1,ceilf(fmaxf(p.x,fmaxf(q.x,w.x)))),y0=fmaxf(0,floorf(fminf(p.y,fminf(q.y,w.y)))),y1=fminf(R-1,ceilf(fmaxf(p.y,fmaxf(q.y,w.y)))); int seen=0;
    for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float a1=((w.x-q.x)*(y+.5f-q.y)-(w.y-q.y)*(x+.5f-q.x))*ia, a2=((p.x-w.x)*(y+.5f-w.y)-(p.y-w.y)*(x+.5f-w.x))*ia, a3=1-a1-a2; if(a1<0||a2<0||a3<0) continue; float z=a1*p.z+a2*q.z+a3*w.z; float*b=&Z[y*R+x]; if(!pass){ if(z>*b) *b=z; } else { if(far_) C[i]++; if(z>=*b-.0012f){ seen=1; if(far_) S[i]++; } } }
    /* too small to meet the middle of a point: is one of its corners in front? */ if(pass&&!seen){ float cx=(p.x+q.x+w.x)/3,cy=(p.y+q.y+w.y)/3,cz=(p.z+q.z+w.z)/3; if(x1-x0<4&&y1-y0<4){ int x=cx,y=cy; if(x>=0&&y>=0&&x<R&&y<R&&cz>=Z[y*R+x]-.004f) seen=1; } }
    if(seen){ A[i]++; if(far_) B[i]++; } } }
 f=fopen(v[2],"wb"); fwrite(A,4,t,f); fwrite(B,4,t,f); fwrite(C,4,t,f); fwrite(S,4,t,f); fclose(f); int ha=0,hb=0; for(int i=0;i<t;i++){ ha+=!A[i]; hb+=!B[i]; } printf("%d triangles, never seen %d, never seen from afar %d\n",t,ha,hb); }
