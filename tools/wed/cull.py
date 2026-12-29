# what nobody can ever see from outside goes
import numpy as np,ctypes,time; t0=time.time()
L=ctypes.CDLL('/home/claude/bride/ras.so'); C=lambda x:x.ctypes.data_as(ctypes.c_void_p)
def ras(S,W,H): T=np.ascontiguousarray(S.reshape(-1,9),np.float64); z=np.full(W*H,-1e9,np.float32); d=np.full(W*H,-1,np.int32); a=np.zeros(W*H,np.float32); b=np.zeros(W*H,np.float32); L.ras(len(T),C(T),W,H,C(z),C(d),C(a),C(b)); return z,d,a,b
d=np.load('/home/claude/bride/fix.npz'); V,T,U=d['V'].astype(np.float64),d['T'],d['UL']; seen=np.zeros(len(T),bool); c0=(V.max(0)+V.min(0))/2; K=1300; W=1500
D=[]
for e,n in ((-12,8),(12,14),(38,10),(65,5),(89,1)):
    for i in range(n): a=2*np.pi*(i+.37*(e>20))/n; D.append((np.cos(np.radians(e))*np.cos(a),np.cos(np.radians(e))*np.sin(a),np.sin(np.radians(e))))
from concurrent.futures import ThreadPoolExecutor as TP
def one(v):
    v=np.array(v); r=np.cross([0,0,1.],v); r/=np.linalg.norm(r); u=np.cross(v,r); P=V-c0; S=np.stack([P@r*K+W/2,P@u*K+W/2,P@v],1)[T]; return np.unique(ras(S,W,W)[1])
with TP(4) as p:
    for q in p.map(one,D): seen[q[q>=0]]=True
print(len(D),'views',seen.sum(),'of',len(T),round(time.time()-t0,1))
v=np.zeros(len(V),bool); v[T[seen].ravel()]=True
for _ in range(2): k=v[T].any(1); v[T[k].ravel()]=True
k=v[T].all(1)
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
Q=T[k]; n=len(V); g=cc(coo_matrix((np.ones(len(Q)*2),(np.r_[Q[:,0],Q[:,1]],np.r_[Q[:,1],Q[:,2]])),shape=(n,n)),False)[1][Q[:,0]]; s=np.bincount(g); big=s[g]>400; k[np.where(k)[0][~big]]=False
u,inv=np.unique(T[k],return_inverse=True); np.savez('cull.npz',V=V[u],T=inv.reshape(-1,3).astype(np.int32),UL=U[k]); print('kept',k.sum(),'pieces',(s>400).sum(),round(time.time()-t0,1))
