# a hooded sweatshirt grown around the body, wide enough to hang; then it is let fall
from see import *; import pickle,ctypes,subprocess,time
from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter,map_coordinates
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
from skimage.measure import marching_cubes
def samples(P,F,h=.004):
    a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; n=np.cross(b-a,c-a); ar=np.linalg.norm(n,axis=1)/2; k=np.maximum(1,np.ceil(ar/h**2)).astype(int); r=np.random.default_rng(1); i=np.repeat(np.arange(len(F)),k); u=r.random((len(i),2)); s=u.sum(1)>1; u[s]=1-u[s]; return a[i]+(b[i]-a[i])*u[:,:1]+(c[i]-a[i])*u[:,1:],nz(n)[i],i
def scene(P,F): s=rs.EmbreeScene(); TriangleMesh(s,P[F].astype(np.float32)); return s
def inside(s,Q):
    v=np.zeros(len(Q),int)
    for d in ((.13,.98,.11),(-.21,-.95,.23),(.93,.12,-.34)):
        d=np.array(d); d/=np.linalg.norm(d); o=Q.copy(); c=np.zeros(len(Q),int); act=np.arange(len(Q))
        for _ in range(12):
            h=s.run(o[act].astype(np.float32),np.repeat(d[None],len(act),0).astype(np.float32),output=True); m=h['primID']>=0; 
            if not m.any(): break
            c[act[m]]+=1; o[act[m]]=o[act[m]]+d*(h['tfar'][m][:,None]+1e-4); act=act[m]
        v+=c%2
    return v>=2
def sdf(P,F,lo,hi,h):
    ax=[np.arange(lo[k],hi[k]+h/2,h) for k in range(3)]; Q=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3); p,n,_=samples(P,F); t=cKDTree(p); d,i=t.query(Q,workers=2); pl=np.abs(np.sum((Q-p[i])*n[i],1)); d=np.where(d<.012,np.minimum(d,np.maximum(pl,d*.0)),d); s=np.ones(len(Q)); nr=d<.12; s[nr]=np.where(inside(scene(P,F),Q[nr]),-1,1); 
    far=~nr; return (d*s).reshape([len(a) for a in ax]),ax
import scipy.sparse as sp
def nb(t,n): i=np.r_[t[:,0],t[:,1],t[:,2]]; j=np.r_[t[:,1],t[:,2],t[:,0]]; m=sp.coo_matrix((np.ones(len(i)*2),(np.r_[i,j],np.r_[j,i])),shape=(n,n)).tocsr(); m.data[:]=1; return m
