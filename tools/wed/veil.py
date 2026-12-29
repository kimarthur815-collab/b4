import numpy as np,ctypes,cv2,time,sys; from scipy.spatial import cKDTree as KD; from look import pic
L=ctypes.CDLL('./cloth.so'); C=lambda a:a.ctypes.data_as(ctypes.c_void_p); t0=time.time(); d=np.load('rig.npz'); V,T=d['V'],d['T']; rng=np.random.default_rng(3)
# the body as a field of distances
n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); A=np.linalg.norm(n,axis=1); n/=A[:,None]+1e-12; k=rng.choice(len(T),260000,p=A/A.sum()); u,v=rng.random((2,len(k))); f=u+v>1; u[f],v[f]=1-u[f],1-v[f]; S=V[T[k,0]]+(V[T[k,1]]-V[T[k,0]])*u[:,None]+(V[T[k,2]]-V[T[k,0]])*v[:,None]; N=n[k]
h=.0085; lo=np.array([-.50,-.02,-.44]); gn=np.ceil((np.array([.42,1.08,.44])-lo)/h).astype(int)+1; X=np.stack(np.meshgrid(*[lo[i]+h*np.arange(gn[i]) for i in range(3)],indexing='ij'),-1).reshape(-1,3); kd=KD(S); D,i=kd.query(X,1,distance_upper_bound=.05,workers=4); far=~np.isfinite(D); i[far]=0; s=np.einsum('ni,ni->n',X-S[i],N[i]); from scipy.ndimage import label; from scipy.ndimage import distance_transform_edt as edt; q=(far|(D>.0075)).reshape(gn); from scipy.ndimage import binary_fill_holes as fill
for j_ in range(gn[1]):
    if lo[1]+j_*h>.80: q[:,j_]=~fill(~q[:,j_])
g=label(q)[0]; out=g==g[1,-2,1]; G=(edt(out)*h-edt(~out)*h).ravel()+.0075-.5*h*np.where(out.ravel(),1,-1); near=(~far)&out.ravel(); G[near]=np.minimum(D[near],.05); G=np.minimum(G,np.linalg.norm(X-[.165,.670,0],axis=1)-.074)
# from inside upwards nothing: the skirt has no hole
G=G.reshape(gn).astype(np.float32); from scipy.ndimage import gaussian_filter; G=gaussian_filter(G,.7); print('field',gn,round(time.time()-t0,1))
NA,NB=81,151; a=np.linspace(-1,1,NA); b=np.linspace(0,1,NB); aa,bb=np.meshgrid(a,b); FR,BK=-.345,1.30; s0=FR+.10*np.abs(aa)**3; s1=BK-.34*np.abs(aa)**2.6; ps=s0+(s1-s0)*bb; hw=np.interp(ps,[-.4,-.1,.3,1.4],[.32,.38,.46,.50]); pz=aa*hw; pat=np.stack([ps,pz],-1).reshape(-1,2).astype(np.float64); idx=np.arange(NA*NB).reshape(NB,NA)
E=[]; W=[]
def link(i,j,w):
    for q in (0,1): E.append(np.stack([i,j],-1).reshape(-1,2)); W.append(np.full(E[-1].shape[0],w)); break
link(idx[:,:-1],idx[:,1:],1.); link(idx[:-1],idx[1:],1.); link(idx[:-1,:-1],idx[1:,1:],.45); link(idx[:-1,1:],idx[1:,:-1],.45); link(idx[:,:-2],idx[:,2:],.20); link(idx[:-2],idx[2:],.20); link(idx[:,:-4],idx[:,4:],.05); link(idx[:-4],idx[4:],.05)
E=np.concatenate(E); W=np.concatenate(W).astype(np.float32); o=rng.permutation(len(E)); E,W=E[o].astype(np.int32),W[o]; r=np.linalg.norm(pat[E[:,0]]-pat[E[:,1]],axis=1).astype(np.float32)
top=V[np.abs(V[:,2])<.01][:,1].max(); cx=-.004; path=np.array([[.9,top+.012],[.10,top+.012],[.0,top+.008],[-.09,top+.0],[-.15,.90],[-.19,.78],[-.45,.015],[-2.,.012]]); q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; q-=q[2]; x=np.stack([np.interp(pat[:,0],q,path[:,0]),np.interp(pat[:,0],q,path[:,1])+.002*rng.standard_normal(len(pat)),pat[:,1]],1).astype(np.float32); p=x.copy(); pin=np.zeros((len(x),4),np.float32); c=np.hypot(pat[:,0]-.012,pat[:,1])<.030; pin[c,:3]=x[c]; pin[c,3]=.6
def go(st,it,dt,mu,drag,wind=(0,0,0)): L.run(len(x),C(x),C(p),len(E),C(E),C(r),C(W),C(G),C(gn.astype(np.int32)),C(lo.astype(np.float32)),ctypes.c_float(h),C(pin),st,it,ctypes.c_float(dt),ctypes.c_float(.009),ctypes.c_float(mu),ctypes.c_float(drag),C(np.array(wind,np.float32))); print(round(time.time()-t0,1),x.min(0).round(2),x.max(0).round(2),flush=True)
go(300,14,1/140,.10,.985); go(200,20,1/140,.2,.97); go(70,45,1/160,.5,.90)
q=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4); F=np.concatenate([q[:,[0,2,1]],q[:,[0,3,2]]]); l=np.linalg.norm(x[E[:,0]]-x[E[:,1]],axis=1)/r; print('stretch',np.percentile(l,[1,50,99,100]).round(3)); np.savez('veil.npz',x=x,pat=pat,F=F,shape=np.array([NB,NA]))
m=np.concatenate([F,F[:,::-1]]); cb=np.where(((q.repeat(1,0)[:,0]//NA//5+q[:,0]%NA//5)%2)[:,None]>0,(235,235,240),(205,205,214)); cb=np.concatenate([cb]*4)
VV=np.concatenate([V,x]); TT=np.concatenate([T,m+len(V)]); cc=np.concatenate([np.full((len(T),3),(120,120,170.)),cb]); cv2.imwrite('veil.jpg',np.hstack([pic(VV,TT,cc,g,8) for g in (0,55,115,180)]))
