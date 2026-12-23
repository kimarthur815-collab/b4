# a quick look at a figure from any side: rays through embree, one lamp beside the eye, a little shade in the folds
import numpy as np,cv2
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
def nz(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def samp(im,uv,lin=True):
    h,w=im.shape[:2]; x=(uv[:,0]%1.)*w-.5; y=(uv[:,1]%1.)*h-.5
    return cv2.remap(im,x.astype(np.float32)[None],y.astype(np.float32)[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)[0].astype(np.float32) if len(x)<32000 else np.concatenate([samp(im,uv[k:k+30000]) for k in range(0,len(x),30000)])
class Look:
    def __init__(s,V,I,N=None,U=None,col=None,nor=None):
        s.V,s.I=V.astype(np.float32),I; s.N=N; s.U=U; s.col=col; s.nor=nor; s.sc=rs.EmbreeScene(); s.m=TriangleMesh(s.sc,s.V[I])
        if U is not None and nor is not None:
            p0,p1,p2=[V[I[:,k]] for k in range(3)]; u0,u1,u2=[U[I[:,k]] for k in range(3)]; e1,e2=p1-p0,p2-p0; a,b=u1-u0,u2-u0; r=1/np.where(np.abs(a[:,0]*b[:,1]-b[:,0]*a[:,1])<1e-14,1e-14,a[:,0]*b[:,1]-b[:,0]*a[:,1]); s.T=(e1*b[:,1:2]-e2*a[:,1:2])*r[:,None]; s.B=(e2*a[:,0:1]-e1*b[:,0:1])*r[:,None]
    def hit(s,o,d): h=s.sc.run(o.astype(np.float32),d.astype(np.float32),output=True); return h['primID'],h['u'],h['v'],h['tfar']
    def shot(s,eye,at,fov=30,w=600,h=800,lamp=(.25,.25),ao=8,bg=18,shade=None,up=(0,1,0),flat=False):
        eye,at=np.array(eye,float),np.array(at,float); f=nz(at-eye); r=nz(np.cross(f,np.array(up,float))); u=np.cross(r,f); t=np.tan(np.radians(fov)/2); X,Y=np.meshgrid((np.arange(w)+.5)/w*2-1,1-(np.arange(h)+.5)/h*2); d=nz(f[None]+(X.ravel()*t*w/h)[:,None]*r+(Y.ravel()*t)[:,None]*u); o=np.repeat(eye[None],len(d),0)
        p,bu,bv,tt=s.hit(o,d); k=p>=0; out=np.full((w*h,3),bg/255.,np.float32); i=np.where(k)[0]
        if not len(i): return (out.reshape(h,w,3)*255).astype(np.uint8)
        tr=s.I[p[i]]; b=np.stack([1-bu[i]-bv[i],bu[i],bv[i]],1); P=o[i]+d[i]*tt[i,None]; p0,p1,p2=[s.V[tr[:,q]] for q in range(3)]; g=nz(np.cross(p1-p0,p2-p0)); n=g if s.N is None else nz(np.einsum('nk,nkj->nj',b,s.N[tr])); 
        c=np.full((len(i),3),.6,np.float32)
        if s.U is not None and s.col is not None: uv=np.einsum('nk,nkj->nj',b,s.U[tr]); c=(samp(s.col,uv)/255.)**2.2
        if s.U is not None and s.nor is not None and not flat: m=samp(s.nor,uv)[:,::-1]/127.5-1; T=nz(s.T[p[i]]-n*np.sum(n*s.T[p[i]],1,keepdims=True)); B=nz(s.B[p[i]]-n*np.sum(n*s.B[p[i]],1,keepdims=True)); n=nz(T*m[:,:1]-B*m[:,1:2]+n*m[:,2:3])
        v=-d[i]; n=np.where((np.sum(n*v,1)<0)[:,None],-n,n); L=eye+r*lamp[0]*np.linalg.norm(at-eye)+u*lamp[1]*np.linalg.norm(at-eye); l=nz(L-P); nl=np.maximum(np.sum(n*l,1),0); gg=np.where((np.sum(g*v,1)<0)[:,None],-g,g); z,_,_,_=s.hit(P+gg*1e-3,l); nl=nl*(z<0); a=np.zeros(len(i)); rng=np.random.default_rng(1)
        for q in range(ao): e=nz(rng.normal(size=(len(i),3))); e=nz(gg+e*.98); z,_,_,tz=s.hit(P+gg*1e-3,e); a+=(z<0)|(tz>.35)
        a=a/ao if ao else 1.; hh=nz(l+v); sp=np.maximum(np.sum(n*hh,1),0)**40*.10*(nl>0); e=c*(nl[:,None]*1.1+.22*np.asarray(a).reshape(-1,1))+sp[:,None]; out[i]=np.clip(e,0,1)**(1/2.2); return (out.reshape(h,w,3)*255).astype(np.uint8)
def sheet(ims,cols): r=[np.hstack(ims[k:k+cols]) for k in range(0,len(ims),cols)]; r[-1]=np.pad(r[-1],((0,0),(0,r[0].shape[1]-r[-1].shape[1]),(0,0))); return np.vstack(r)
