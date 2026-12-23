# a quick look from outside, flat grey light: view.py
import sys; sys.path.insert(0,'/home/claude/work/hand')
from build import *
def draw(V,N,F,U,FU,tex,R,size=(700,700),scale=2600,c=(0,0)):
    W,Hh=size; P=V@R.T; Nn=N@R.T; x=P[:,0]*scale+W/2+c[0]; y=-P[:,1]*scale+Hh/2+c[1]; z=P[:,2]; img=np.full((Hh,W,3),60,'f4'); zb=np.full((Hh,W),-1e9,'f4'); L=norm(np.array([-.4,.7,.6])); th,tw=tex.shape[:2]
    T=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]]); TU=np.vstack([FU[:,[0,1,2]],FU[:,[0,2,3]]])
    for t,u in zip(T,TU):
        X=x[t];Y=y[t]; x0,x1=int(max(0,X.min())),int(min(W-1,X.max()+1)); y0,y1=int(max(0,Y.min())),int(min(Hh-1,Y.max()+1))
        if x1<=x0 or y1<=y0: continue
        d=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0])
        if abs(d)<1e-9: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); a=((X[1]-gx)*(Y[2]-gy)-(X[2]-gx)*(Y[1]-gy))/d; b=((X[2]-gx)*(Y[0]-gy)-(X[0]-gx)*(Y[2]-gy))/d; e=1-a-b; m=(a>=-1e-4)&(b>=-1e-4)&(e>=-1e-4)
        if not m.any(): continue
        zz=a*z[t[0]]+b*z[t[1]]+e*z[t[2]]; s=zb[y0:y1+1,x0:x1+1]; m&=zz>s
        if not m.any(): continue
        s[m]=zz[m]; n=norm(a[...,None]*Nn[t[0]]+b[...,None]*Nn[t[1]]+e[...,None]*Nn[t[2]]); sh=.35+.65*np.clip(n@L,0,1); q=a[...,None]*U[u[0]]+b[...,None]*U[u[1]]+e[...,None]*U[u[2]]; px=np.clip((q[...,0]*tw).astype(int),0,tw-1); py=np.clip(((1-q[...,1])*th).astype(int),0,th-1); col=tex[py,px].astype('f4')*sh[...,None]; img[y0:y1+1,x0:x1+1][m]=col[m]
    return img.clip(0,255).astype('u1')
