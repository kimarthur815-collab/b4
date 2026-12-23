// cloth that falls on a body: distances between points that want to keep their length, and a field that says how far the skin is
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { const float*d; int nx,ny,nz; float lx,ly,lz,h; } Field;
static float at(const Field*f,float x,float y,float z,float*g){ float a=(x-f->lx)/f->h,b=(y-f->ly)/f->h,c=(z-f->lz)/f->h; if(a<0)a=0; if(b<0)b=0; if(c<0)c=0; if(a>f->nx-1.001f)a=f->nx-1.001f; if(b>f->ny-1.001f)b=f->ny-1.001f; if(c>f->nz-1.001f)c=f->nz-1.001f; int i=a,j=b,k=c; float u=a-i,v=b-j,w=c-k; const float*p=f->d+((long)i*f->ny+j)*f->nz+k; long X=(long)f->ny*f->nz,Y=f->nz;
  float c000=p[0],c001=p[1],c010=p[Y],c011=p[Y+1],c100=p[X],c101=p[X+1],c110=p[X+Y],c111=p[X+Y+1];
  float x00=c000+(c100-c000)*u,x01=c001+(c101-c001)*u,x10=c010+(c110-c010)*u,x11=c011+(c111-c011)*u; float y0=x00+(x10-x00)*v,y1=x01+(x11-x01)*v; 
  if(g){ g[2]=(y1-y0)/f->h; g[1]=((x10-x00)*(1-w)+(x11-x01)*w)/f->h; float d0=(c100-c000)*(1-v)+(c110-c010)*v,d1=(c101-c001)*(1-v)+(c111-c011)*v; g[0]=(d0*(1-w)+d1*w)/f->h; } return y0+(y1-y0)*w; }
// P: places, n; E: pairs, R: their length, C: how soft (compliance), m; pin: place wanted and how strongly; thick: distance kept from the skin for every point
void run(float*P,int n,const int*E,const float*R,const float*C,int m,const float*want,const float*pin,const float*thick,const float*D,int nx,int ny,int nz,float lx,float ly,float lz,float h,int frames,int sub,float grav,float mu,float damp,float push){
  Field f={D,nx,ny,nz,lx,ly,lz,h}; float dt=1.f/60/sub; float*V=calloc(n*3,4),*Q=malloc(n*12); 
  for(int fr=0;fr<frames;fr++) for(int s=0;s<sub;s++){ memcpy(Q,P,n*12);
    for(int i=0;i<n*3;i++) V[i]*=damp; for(int i=0;i<n;i++) V[i*3+1]-=grav*dt; for(int i=0;i<n*3;i++) P[i]+=V[i]*dt;
    for(int k=0;k<m;k++){ int a=E[k*2]*3,b=E[k*2+1]*3; float x=P[a]-P[b],y=P[a+1]-P[b+1],z=P[a+2]-P[b+2],l=sqrtf(x*x+y*y+z*z)+1e-9f; float al=C[k]/(dt*dt),q=(l-R[k])/(l*(2+al)); x*=q;y*=q;z*=q; P[a]-=x;P[a+1]-=y;P[a+2]-=z; P[b]+=x;P[b+1]+=y;P[b+2]+=z; }
    for(int i=0;i<n;i++){ float*p=P+i*3; if(pin[i]>0){ for(int c=0;c<3;c++) p[c]+=(want[i*3+c]-p[c])*pin[i]; } float g[3],d=at(&f,p[0],p[1],p[2],g)-thick[i]; if(d<0){ float l=sqrtf(g[0]*g[0]+g[1]*g[1]+g[2]*g[2])+1e-6f; g[0]/=l;g[1]/=l;g[2]/=l; float dd=-d; if(dd>push) dd=push; p[0]+=g[0]*dd;p[1]+=g[1]*dd;p[2]+=g[2]*dd; float t[3]={p[0]-Q[i*3],p[1]-Q[i*3+1],p[2]-Q[i*3+2]}; float nn=t[0]*g[0]+t[1]*g[1]+t[2]*g[2]; t[0]-=nn*g[0];t[1]-=nn*g[1];t[2]-=nn*g[2]; float tl=sqrtf(t[0]*t[0]+t[1]*t[1]+t[2]*t[2])+1e-9f, k=mu*dd/tl; if(k>1)k=1; p[0]-=t[0]*k;p[1]-=t[1]*k;p[2]-=t[2]*k; } }
    for(int i=0;i<n*3;i++) V[i]=(P[i]-Q[i])/dt; }
  free(V); free(Q); }
