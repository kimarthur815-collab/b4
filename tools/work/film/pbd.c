// cloth out of points that keep their distances. the body is a field of distances on a grid
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float F;
static int NX,NY,NZ; static F O[3],Hs; static const F*S;
void field(const F*s,int nx,int ny,int nz,const F*o,F h){S=s;NX=nx;NY=ny;NZ=nz;Hs=h;memcpy(O,o,12);}
static F at(F x,F y,F z){ F a=(x-O[0])/Hs,b=(y-O[1])/Hs,c=(z-O[2])/Hs; if(a<0)a=0; if(b<0)b=0; if(c<0)c=0; if(a>NX-1.001f)a=NX-1.001f; if(b>NY-1.001f)b=NY-1.001f; if(c>NZ-1.001f)c=NZ-1.001f; int i=a,j=b,k=c; a-=i;b-=j;c-=k;
#define G(i,j,k) S[((i)*NY+(j))*NZ+(k)]
 return (1-a)*((1-b)*((1-c)*G(i,j,k)+c*G(i,j,k+1))+b*((1-c)*G(i,j+1,k)+c*G(i,j+1,k+1)))+a*((1-b)*((1-c)*G(i+1,j,k)+c*G(i+1,j,k+1))+b*((1-c)*G(i+1,j+1,k)+c*G(i+1,j+1,k+1))); }
static void grad(const F*p,F*g){ F e=Hs*.75f; g[0]=at(p[0]+e,p[1],p[2])-at(p[0]-e,p[1],p[2]); g[1]=at(p[0],p[1]+e,p[2])-at(p[0],p[1]-e,p[2]); g[2]=at(p[0],p[1],p[2]+e)-at(p[0],p[1],p[2]-e); F l=sqrtf(g[0]*g[0]+g[1]*g[1]+g[2]*g[2])+1e-9f; g[0]/=l;g[1]/=l;g[2]/=l; }
// x: points, w: 1 free 0 held, E: pairs, L: how long each is, K: how stiff when pulled, C: how stiff when pushed together, tgt: where the held ones go
void run(F*x,const F*w,int n,const int*E,const F*L,const F*K,const F*C,int m,int steps,int it,F dt,const F*gv,F suck,F thick,F fric,F damp,const F*tgt,int nf,const int*T,F selfd){
 F*v=calloc(n*3,4),*p=malloc(n*12),*x0=malloc(n*12); memcpy(x0,x,n*12);
 for(int s=0;s<steps;s++){ F u=(s+1.f)/(steps*.6f); if(u>1)u=1; u=u*u*(3-2*u);
  for(int i=0;i<n;i++){ F*q=x+i*3,*r=v+i*3; if(w[i]==0){ for(int a=0;a<3;a++)p[i*3+a]=x0[i*3+a]+(tgt[i*3+a]-x0[i*3+a])*u; continue; }
   F d=at(q[0],q[1],q[2]),g[3]; grad(q,g); F f=suck*(d>thick*1.6f?1:.4f); for(int a=0;a<3;a++){ r[a]=(r[a]+(gv[a]-g[a]*f)*dt)*damp; p[i*3+a]=q[a]+r[a]*dt; } }
  for(int k=0;k<it;k++){
   for(int e=0;e<m;e++){ int a=E[e*2],b=E[e*2+1]; F wa=w[a],wb=w[b],W=wa+wb; if(W==0)continue; F*A=p+a*3,*B=p+b*3; F dx=B[0]-A[0],dy=B[1]-A[1],dz=B[2]-A[2],l=sqrtf(dx*dx+dy*dy+dz*dz)+1e-9f,c=l-L[e]; F q=(c>0?K[e]:C[e])*c/(l*W); dx*=q;dy*=q;dz*=q; A[0]+=dx*wa;A[1]+=dy*wa;A[2]+=dz*wa;B[0]-=dx*wb;B[1]-=dy*wb;B[2]-=dz*wb; }
   if(k%2==1||k==it-1) for(int i=0;i<n;i++){ if(w[i]==0)continue; F*q=p+i*3; F d=at(q[0],q[1],q[2]); if(d<thick){ F g[3]; grad(q,g); F h=thick-d; q[0]+=g[0]*h;q[1]+=g[1]*h;q[2]+=g[2]*h; F t[3]={q[0]-x[i*3],q[1]-x[i*3+1],q[2]-x[i*3+2]},nn=t[0]*g[0]+t[1]*g[1]+t[2]*g[2]; for(int a=0;a<3;a++)q[a]-=(t[a]-nn*g[a])*fric; } }
  }
  for(int i=0;i<n*3;i++){ v[i]=(p[i]-x[i])/dt; F lim=.6f; if(v[i]>lim)v[i]=lim; if(v[i]<-lim)v[i]=-lim; x[i]=p[i]; }
 } free(v);free(p);free(x0); }
