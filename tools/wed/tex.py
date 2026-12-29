# baked pictures -> what the game draws with. colour (its root) with shade in the fourth; folds, roughness, skin
import numpy as np,cv2,ctypes,time,sys; from PIL import Image; S=int(sys.argv[1]); t0=time.time(); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
L=ctypes.CDLL('/home/claude/bride/ras.so'); C=lambda x:x.ctypes.data_as(ctypes.c_void_p); nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def ras(Q,W,H): T=np.ascontiguousarray(Q.reshape(-1,9),np.float64); z=np.full(W*H,-1e9,np.float32); d=np.full(W*H,-1,np.int32); a=np.zeros(W*H,np.float32); b=np.zeros(W*H,np.float32); L.ras(len(T),C(T),W,H,C(z),C(d),C(a),C(b)); return d,a,b
r=np.load('rig.npz'); V,T=r['V0'],r['T']; uv=np.load('uv.npz')['UL'].astype(float); s=np.load('sheet.npz')['s']; k=np.where(s==S)[0]; U=np.stack([uv[...,0],1-uv[...,1]],-1); R=2048
F=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); VN=np.zeros_like(V); [np.add.at(VN,T[:,j],F) for j in range(3)]; VN=nz(VN)
b=np.load(f'bake{S}.npz'); c=b['col'].astype(np.float32); n=b['nor'].astype(np.float32); ao=b['ao'][...,0].astype(np.float32); ro=b['orm'][...,1].astype(np.float32); ok=(c[...,3]>.5)&(n[...,3]>.5)
q=U[k]*R-.5; d,a_,b_=ras(np.concatenate([q,np.zeros((len(k),3,1))],-1),R,R); i=np.where((d>=0)&ok.ravel())[0]; t=k[d[i]]; B=np.stack([1-a_[i]-b_[i],a_[i],b_[i]],1); N=nz(np.einsum('nj,njk->nk',B,VN[T[t]])); e1,e2=V[T[t,1]]-V[T[t,0]],V[T[t,2]]-V[T[t,0]]; u1,u2=U[t,1]-U[t,0],U[t,2]-U[t,0]
X,Y=np.cross(e2,N),np.cross(N,e1); Tt=X*u1[:,:1]+Y*u2[:,:1]; Bt=X*u1[:,1:]+Y*u2[:,1:]; iv=1/np.sqrt(np.maximum(np.maximum((Tt*Tt).sum(1),(Bt*Bt).sum(1)),1e-20)); Tt*=iv[:,None]; Bt*=iv[:,None]
m=n.reshape(-1,4)[i,:3]*2-1; m=nz(np.stack([m[:,0],m[:,2],-m[:,1]],1)); cz=np.maximum((m*N).sum(1),.12); m=m-N*((m*N).sum(1))[:,None]; g=np.sqrt((m*m).sum(1)+cz*cz); m/=g[:,None]
a11,a12,a22=(Tt*Tt).sum(1),(Tt*Bt).sum(1),(Bt*Bt).sum(1); y1,y2=(m*Tt).sum(1),(m*Bt).sum(1); D=a11*a22-a12*a12; D=np.where(np.abs(D)<1e-4,1e-4,D); q=np.clip(np.stack([(a22*y1-a12*y2)/D,(a11*y2-a12*y1)/D],1),-.95,.95); print(S,'bend',np.abs(q).mean().round(3),'pixels',len(i),round(time.time()-t0,1))
P=np.zeros((R*R,3),np.float32); P[i]=np.einsum('nj,njk->nk',B,V[T[t]]); P=P.reshape(R,R,3); nq=np.zeros((R*R,2),np.float32); nq[i]=q; nq=nq.reshape(R,R,2); good=np.zeros(R*R,np.uint8); good[i]=1; good=good.reshape(R,R)
rgb=c[...,:3]; lin=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4); lum=rgb@np.array([.3,.59,.11],np.float32)
if S==0:
    hair=ss(.42,.30,lum); warm=ss(.035,.075,rgb[...,0]-rgb[...,2]); skin=warm*(1-hair)*((P[...,1]>.80)|(P[...,1]<.575)|(P[...,0]>.03)&(np.abs(P[...,2])<.09)&(P[...,1]>.76)); skin=cv2.GaussianBlur(skin.astype(np.float32),(0,0),1.5); ro=np.where(hair>.5,np.clip(ro,.34,.7),np.where(skin>.5,.46,np.clip(ro,.45,.9)))
    lin=lin*(1+.10*(1-hair)[...,None]*(1-skin[...,None])); 
else: skin=np.zeros((R,R),np.float32); ro=np.clip(ro,.42,.85)
# the white of the dress: fresh white, a little warm, as the satin in the picture
w=(1-ss(.0,.02,skin))*ss(.45,.62,lum); lin=lin*(1+w[...,None]*(np.array([.18,.165,.13],np.float32))); aw=cv2.GaussianBlur(ao*good,(0,0),2.2)/np.maximum(cv2.GaussianBlur(good.astype(np.float32),(0,0),2.2),1e-3); ao=np.clip(aw,.06,1)
# around every piece its own edge goes on
_,lab=cv2.distanceTransformWithLabels(1-good,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); idx=np.zeros(lab.max()+1,np.int64); idx[lab[good>0]]=np.where(good.ravel())[0]; j=idx[lab].ravel(); f=lambda x:x.reshape(R*R,-1)[j].reshape(R,R,-1)
A=np.concatenate([np.sqrt(np.clip(f(lin),0,1)),f(ao)],-1); Bm=np.concatenate([f(nq)*.5+.5,f(ro),f(skin)],-1)
for nme,I in (('c',A),('n',Bm)): im=(np.clip(I,0,1)*255+.5).astype(np.uint8); np.save(f't{S}{nme}.npy',im); Image.fromarray(im,'RGBA').save(f't{S}{nme}.webp',quality=84,alpha_quality=80,method=4,exact=True)
print(round(time.time()-t0,1))
