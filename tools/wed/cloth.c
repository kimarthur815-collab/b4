// thread by thread: a sheet of points that keep their distance, and a body it may not enter
#include <math.h>
#include <string.h>
static float at(const float*g,const int*n,const float*lo,float h,const float*p,float*N){ float f[3]; int i[3]; for(int k=0;k<3;k++){ float q=(p[k]-lo[k])/h; if(q<1||q>n[k]-2.01f) return 9; i[k]=(int)q; f[k]=q-i[k]; }
#define S(a,b,c) g[((i[0]+a)*n[1]+i[1]+b)*n[2]+i[2]+c]
  float c00=S(0,0,0)*(1-f[2])+S(0,0,1)*f[2],c01=S(0,1,0)*(1-f[2])+S(0,1,1)*f[2],c10=S(1,0,0)*(1-f[2])+S(1,0,1)*f[2],c11=S(1,1,0)*(1-f[2])+S(1,1,1)*f[2]; float c0=c00*(1-f[1])+c01*f[1],c1=c10*(1-f[1])+c11*f[1];
  N[0]=c1-c0; N[1]=(c01-c00)*(1-f[0])+(c11-c10)*f[0]; N[2]=((S(0,0,1)-S(0,0,0))*(1-f[1])+(S(0,1,1)-S(0,1,0))*f[1])*(1-f[0])+((S(1,0,1)-S(1,0,0))*(1-f[1])+(S(1,1,1)-S(1,1,0))*f[1])*f[0]; float l=sqrtf(N[0]*N[0]+N[1]*N[1]+N[2]*N[2])+1e-9f; for(int k=0;k<3;k++) N[k]/=l; return c0*(1-f[0])+c1*f[0]; }
void run(int n,float*x,float*o,int m,const int*e,const float*r,const float*w,const float*g,const int*gn,const float*glo,float gh,const float*pin,int steps,int it,float dt,float thick,float mu,float drag,const float*wind){
  for(int s=0;s<steps;s++){ for(int i=0;i<n;i++) for(int k=0;k<3;k++){ float v=(x[i*3+k]-o[i*3+k])*drag; if(v>.006f)v=.006f; if(v<-.006f)v=-.006f; o[i*3+k]=x[i*3+k]; x[i*3+k]+=v+((k==1?-9.8f/1.66f:0)+wind[k])*dt*dt; }
    for(int q=0;q<it;q++){ for(int c=0;c<m;c++){ float*a=x+3*e[c*2],*b=x+3*e[c*2+1]; float d[3]={b[0]-a[0],b[1]-a[1],b[2]-a[2]}; float l=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2])+1e-9f, k=w[c]; if(l<r[c]) k*=(k<.3f?1.f:.35f); k*=.5f*(l-r[c])/l; for(int j=0;j<3;j++){ a[j]+=d[j]*k; b[j]-=d[j]*k; } }
      if(q%2==1||q==it-1) for(int i=0;i<n;i++){ float*p=x+i*3,N[3]; float d=at(g,gn,glo,gh,p,N); if(d<thick){ float u=thick-d; if(u>.02f) u=.02f; for(int j=0;j<3;j++) p[j]+=N[j]*u; float v[3],t=0; for(int j=0;j<3;j++) v[j]=p[j]-o[i*3+j]; for(int j=0;j<3;j++) t+=v[j]*N[j]; float f=mu*(p[1]>.93f?3.f:1.f); if(f>1)f=1; for(int j=0;j<3;j++) p[j]-=(v[j]-N[j]*t)*f; } if(p[1]<.004f){ p[1]=.004f; p[0]-=(p[0]-o[i*3])*.5f; p[2]-=(p[2]-o[i*3+2])*.5f; } if(pin[i*4+3]>0) for(int j=0;j<3;j++) p[j]+=(pin[i*4+j]-p[j])*pin[i*4+3]; } } } }
