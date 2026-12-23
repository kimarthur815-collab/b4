# a hooded sweatshirt grown around the body, wide enough to hang; then it is let fall
from see import *; import pickle,ctypes,subprocess,time
from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter,map_coordinates
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
from skimage.measure import marching_cubes
S=pickle.load(open('s1.pkl','rb')); V,VP,W,G,at=S['V'],S['VP'],S['W'],S['G'],{n:i for i,n in enumerate(S['bones'])}; HD=S['HD']; t0=time.time()
F=tri(*G['body'])[0]; TF=tri(*G['helper-tights'])[0]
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
# parts of the body: arms by themselves, the head by itself, the rest
arm=W[:,[at[s+b] for s in('Left','Right') for b in('Arm','ForeArm','Hand')]].sum(1); head=W[:,at['Head']]
eye=np.array([V[np.unique(G['helper-l-eye'][0])].mean(0),V[np.unique(G['helper-r-eye'][0])].mean(0)]).mean(0); print('eyes at',eye.round(3))
fa=arm[F].mean(1)>.5; fh=(V[F].mean(1)[:,1]>eye[1]-.16)&~fa; lo,hi=np.array([-.24,.74,-.60]),np.array([.28,1.86,.60]); h=.0075
import os
if os.path.exists('sdf.pkl'): D,ax=pickle.load(open('sdf.pkl','rb'))
else: D=[]; 
if not len(D):
    for m in (fa,fh,~fa&~fh): d,ax=sdf(V,F[m],lo,hi,h); D.append(d); print('part',m.sum(),round(time.time()-t0,1))
    full,_=sdf(V,F,lo,hi,h); D.append(full); pickle.dump((D,ax),open('sdf.pkl','wb'))
smin=lambda a,b,k: (lambda q: b*(1-q)+a*q-k*q*(1-q))(np.clip(.5+.5*(b-a)/k,0,1))
# distance outside the parts; signs of open parts are only trusted together with the whole
sg=np.where(D[3]<0,-1,1); da,dh,db=[np.abs(d) for d in D[:3]]; whole=D[3]
da=np.where(sg<0,np.minimum(-np.abs(whole),0),da); dh=np.where(sg<0,-np.abs(whole),dh); db=np.where(sg<0,-np.abs(whole),db)
X,Y,Z=np.meshgrid(*ax,indexing='ij')
wide=.027+.010*np.clip((1.30-Y)/.35,0,1) # looser towards the waist
from scipy.spatial import ConvexHull
hv=V[np.unique(F[fh])]; hv=hv[hv[:,1]>eye[1]-.125]; top=hv[:,1].max(); xb=hv[:,0].min(); more_=np.array([[xb-.004,top-.045,0],[xb+.02,top+.004,0],[xb-.012,eye[1]-.02,.02],[xb-.012,eye[1]-.02,-.02],[xb-.006,eye[1]-.11,.03],[xb-.006,eye[1]-.11,-.03],[eye[0]-.02,top-.004,.03],[eye[0]-.02,top-.004,-.03]]); q=ConvexHull(np.vstack([hv,more_])).equations
dc=np.full(X.shape,-9.); 
for n0,n1,n2,d0 in q: dc=np.maximum(dc,n0*X+n1*Y+n2*Z+d0)
body_=smin(db-wide,dc-.026,.095); f=smin(body_,da-.0205,.030); f=gaussian_filter(f,1.0)
v,t,_,_=marching_cubes(f,0.); v=v*h+lo; t=t[:,::-1] if np.sum(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])*(v[t].mean(1)-v.mean(0)))<0 else t; print('grown',v.shape,t.shape,round(time.time()-t0,1))
# openings: wrists, hem, face
c=v[t].mean(1); keep=np.ones(len(t),bool); hip=(HD['upperleg01.L']+HD['upperleg01.R'])/2; HEM=hip[1]-.035; ARM={}
for s in ('L','R'):
    a,b=HD['lowerarm01.'+s],HD['wrist.'+s]; e=nz(b-a); sg_=-1 if s=='L' else 1; far=(c-b)@e; near_=np.linalg.norm((c-b)-far[:,None]*e,axis=1)<.12; keep&=~((far>.012)&(c[:,2]*sg_>.25)); ARM[s]=(HD['upperarm01.'+s],a,b)
keep&=c[:,1]>HEM; yc=eye[1]-.034; xc=eye[0]-.075; ell=((c[:,2]/(.074-.030*np.clip((yc-c[:,1])/.12,0,1)**2))**2+((c[:,1]-yc)/.118)**2<1)&(c[:,0]>xc); keep&=~ell; t=t[keep]
# the biggest piece only
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
A_=sp.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(len(v),)*2); _,lab=connected_components(A_,False); big=np.argmax(np.bincount(lab[t[:,0]])); t=t[lab[t[:,0]]==big]; us,inv=np.unique(t,return_inverse=True); v=v[us]; t=inv.reshape(-1,3)
# even triangles: slide the points along the surface
def nb(t,n): i=np.r_[t[:,0],t[:,1],t[:,2]]; j=np.r_[t[:,1],t[:,2],t[:,0]]; m=sp.coo_matrix((np.ones(len(i)*2),(np.r_[i,j],np.r_[j,i])),shape=(n,n)).tocsr(); m.data[:]=1; return m
NB=nb(t,len(v)); deg=np.asarray(NB.sum(1)).ravel(); 
e=np.sort(np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]],1); ue,ec=np.unique(e,axis=0,return_counts=True); rim=np.zeros(len(v),bool); rim[ue[ec==1].ravel()]=True; RB=nb(np.c_[ue[ec==1],ue[ec==1][:,0]],len(v)); rd=np.maximum(np.asarray(RB.sum(1)).ravel(),1)
for _ in range(12):
    a=NB@v/deg[:,None]; b=RB@v/rd[:,None]; v=np.where(rim[:,None],v*.4+b*.6,v*.5+a*.5) if _<3 else np.where(rim[:,None],v*.4+b*.6,(lambda n:(lambda d:v+.5*(d-n*np.sum(d*n,1,keepdims=True)))(a-v))(normals(v,t)))
print('hoodie',v.shape,t.shape,'edge',np.linalg.norm(v[ue[:,0]]-v[ue[:,1]],axis=1).mean().round(4),round(time.time()-t0,1))
pickle.dump(dict(v=v,t=t,rim=rim,ue=ue,HEM=HEM,ARM=ARM,eye=eye,yc=yc,xc=xc),open('hood0.pkl','wb'))
if __name__=='__main__':
    M=[(v,t,np.zeros((len(v),2)),(120,120,125),None)]; us,inv=np.unique(F,return_inverse=True); M.append((V[us],inv.reshape(-1,3),np.zeros((len(us),2)),(140,170,210),None)); c=np.array([0,1.25,0]); I_=shots(M,[((3.2,1.3,0),c,24),((2.2,1.4,2.2),c,24),((-3.2,1.3,0),c,24),((.2,1.6,1.4),(0,1.55,0),24)]); cv2.imwrite('../out/me3.jpg',np.hstack(I_))
