// how much of the open air every point sees: looks at the shape from many sides
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define R 640
void ao(const float*V,const float*N,int nv,const int*T,int nt,int nd,float bias,float reach,float*out){
  float*z=malloc(sizeof(float)*R*R),*P=malloc(sizeof(float)*3*nv),*w=calloc(nv,4); memset(out,0,4*nv);
  float c[3]={0,0,0},lo[3]={9,9,9},hi[3]={-9,-9,-9}; for(int i=0;i<nv;i++)for(int k=0;k<3;k++){ float a=V[i*3+k]; if(a<lo[k])lo[k]=a; if(a>hi[k])hi[k]=a; } float r=0; for(int k=0;k<3;k++){ c[k]=(lo[k]+hi[k])/2; r+=(hi[k]-lo[k])*(hi[k]-lo[k])/4; } r=sqrtf(r)*1.02; float S=R/(2*r);
  for(int d=0;d<nd;d++){ float y=1-2*(d+.5f)/nd,q=sqrtf(1-y*y),a=d*2.39996323f,D[3]={q*cosf(a),y,q*sinf(a)},A[3]={fabsf(D[1])<.9f?0:1,fabsf(D[1])<.9f?1:0,0},X[3],Y[3]; X[0]=A[1]*D[2]-A[2]*D[1];X[1]=A[2]*D[0]-A[0]*D[2];X[2]=A[0]*D[1]-A[1]*D[0]; float l=sqrtf(X[0]*X[0]+X[1]*X[1]+X[2]*X[2]); for(int k=0;k<3;k++)X[k]/=l; Y[0]=D[1]*X[2]-D[2]*X[1];Y[1]=D[2]*X[0]-D[0]*X[2];Y[2]=D[0]*X[1]-D[1]*X[0];
    for(int i=0;i<R*R;i++)z[i]=-9; for(int i=0;i<nv;i++){ float p[3]={V[i*3]-c[0],V[i*3+1]-c[1],V[i*3+2]-c[2]}; P[i*3]=(p[0]*X[0]+p[1]*X[1]+p[2]*X[2]+r)*S; P[i*3+1]=(p[0]*Y[0]+p[1]*Y[1]+p[2]*Y[2]+r)*S; P[i*3+2]=p[0]*D[0]+p[1]*D[1]+p[2]*D[2]; }
    for(int t=0;t<nt;t++){ const float*a=P+3*T[t*3],*b=P+3*T[t*3+1],*e=P+3*T[t*3+2]; float x0=fminf(a[0],fminf(b[0],e[0])),x1=fmaxf(a[0],fmaxf(b[0],e[0])),y0=fminf(a[1],fminf(b[1],e[1])),y1=fmaxf(a[1],fmaxf(b[1],e[1])); float dt=(b[0]-a[0])*(e[1]-a[1])-(e[0]-a[0])*(b[1]-a[1]); if(fabsf(dt)<1e-9f)continue; int X0=(int)floorf(x0-.5f),X1=(int)ceilf(x1),Y0=(int)floorf(y0-.5f),Y1=(int)ceilf(y1); if(X0<0)X0=0;if(Y0<0)Y0=0;if(X1>R-1)X1=R-1;if(Y1>R-1)Y1=R-1;
      for(int yy=Y0;yy<=Y1;yy++)for(int xx=X0;xx<=X1;xx++){ float gx=xx+.5f,gy=yy+.5f,u=((b[0]-gx)*(e[1]-gy)-(e[0]-gx)*(b[1]-gy))/dt,v=((e[0]-gx)*(a[1]-gy)-(a[0]-gx)*(e[1]-gy))/dt,s=1-u-v; if(u<0||v<0||s<0)continue; float h=u*a[2]+v*b[2]+s*e[2]; float*q2=z+yy*R+xx; if(h>*q2)*q2=h; } }
    for(int i=0;i<nv;i++){ float n=N[i*3]*D[0]+N[i*3+1]*D[1]+N[i*3+2]*D[2]; if(n<=.02f)continue; int xx=(int)P[i*3],yy=(int)P[i*3+1]; if(xx<1||yy<1||xx>R-2||yy>R-2)continue; float h=P[i*3+2],o=0; for(int j=0;j<2;j++)for(int k=0;k<2;k++){ float g=z[(int)(P[i*3+1]-.5f+j)*R+(int)(P[i*3]-.5f+k)]-h-bias/fmaxf(n,.25f); if(g>0) o+=.25f*(g<reach?1.f:fmaxf(.35f,1-(g-reach)*4)); } w[i]+=n; out[i]+=n*(1-o); } }
  for(int i=0;i<nv;i++) out[i]=w[i]>0?out[i]/w[i]:1; free(z);free(P);free(w); }
