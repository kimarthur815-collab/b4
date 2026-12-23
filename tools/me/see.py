# several meshes with a picture each, looked at together
import sys; sys.path.insert(0,'/home/claude/work/me'); sys.path.insert(0,'/home/claude/b4-no-exit/tools/monsters')
from mh import *; import cv2; from view import Look,sheet
def tri(F,FT): return np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]]),np.vstack([FT[:,[0,1,2]],FT[:,[0,2,3]]])
def corner(V,F,FT,T):
    """one point for every pair of place and picture place"""
    k=F.astype(np.int64)*10**6+FT; u,i,inv=np.unique(k.ravel(),return_index=True,return_inverse=True); return V[F.ravel()[i]],inv.reshape(F.shape),T[FT.ravel()[i]]
def normals(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],n)
    return nz(N)
def join(M,res=1024):
    """M: [(V, tri, uv 0..1 with v up, picture or colour, normals or None)]"""
    VV,FF,UU,NN,TX=[],[],[],[],[]; n=0; K=len(M)
    for q,(V,F,U,tx,N) in enumerate(M):
        if isinstance(tx,(tuple,list)): tx=np.full((8,8,3),tx,'u1')
        TX.append(cv2.resize(tx[...,:3],(res,res),interpolation=cv2.INTER_AREA)); VV.append(V); FF.append(F+n); UU.append(np.c_[(np.clip(U[:,0],.0005,.9995)+q)/K,1-np.clip(U[:,1],.0005,.9995)]); NN.append(N if N is not None else normals(V,F)); n+=len(V)
    return np.vstack(VV),np.vstack(FF),np.vstack(UU),np.hstack(TX),np.vstack(NN)
def shots(M,cams,w=420,h=640,**k):
    V,F,U,tx,N=join(M); L=Look(V,F,N,U,tx,None); return [L.shot(e,a,fov=f,w=w,h=h,**k) for e,a,f in cams]
