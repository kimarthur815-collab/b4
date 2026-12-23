# frames of the sheet -> a middle shape and the main ways it moves, small numbers for the download
import sys; sys.path.insert(0,'/home/claude/work/mon'); from make import *; import base64,json
F=np.load(D+'cloth/frames.npz'); nx,nz_=int(F['nx']),int(F['nz']); n=nx*nz_
i=np.arange(n).reshape(nx,nz_); a,b,c,d=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel(); T=np.concatenate([np.stack([a,c,b],1),np.stack([a,d,c],1)])
def loopy(R): # two rounds -> one whose end runs into its beginning
    p=len(R)//2; q=R[p:].copy(); K=int(p*.30)
    for k in range(K): t=(k+1)/(K+1); t=t*t*(3-2*t); q[p-K+k]=q[p-K+k]*(1-t)+R[p-K+k]*t
    return q
C={}; S=[]; FPS=60
for k,step,lp in (('sit',7,1),('rise',3,0),('walk',3,1),('drop',3,0)):
    R=F[k]; dur=len(R)/FPS/(2 if lp else 1)
    if lp: R=loopy(R); m=int(round(len(R)/step)); t=np.arange(m)*len(R)/m; i0=np.floor(t).astype(int); f=(t-i0)[:,None,None]; Q=R[i0]*(1-f)+R[(i0+1)%len(R)]*f
    else: Q=R[np.r_[0:len(R)-1:step,len(R)-1]]; dur=(len(Q)-1)*step/FPS
    C[k]=dict(o=len(S),f=len(Q),d=round(dur,4),loop=bool(lp)); S+=list(Q.astype(np.float64))
S=np.array(S); print(S.shape,C)
# where the sheet is coarse its corners are rounded off; over the face nothing is touched
sz=np.sqrt(np.gradient(F['X'])[:,None]*np.gradient(F['Z'])[None]); kk=np.clip((sz-.018)/.03,0,1)[None,:,:,None]*.55; g_=S.reshape(len(S),nx,nz_,3)
for _ in range(2): p_=np.pad(g_,((0,0),(1,1),(1,1),(0,0)),'edge'); g_=g_+kk*((p_[:,2:,1:-1]+p_[:,:-2,1:-1]+p_[:,1:-1,2:]+p_[:,1:-1,:-2])/4-g_)
S=g_.reshape(len(S),n,3); S[...,1]=np.maximum(S[...,1],.004) 
AO=np.zeros(S.shape[:2]); t0=time.time(); rn=np.random.default_rng(2); dirs=nz(rn.normal(size=(20,3)))
for k,V in enumerate(S):
    N=smooth_normals(V,T); s=tm(V,T); g=np.zeros(n)
    for d_ in dirs: dd=nz(N*1.02+d_); P,Tt,_,_=runs(s,V+N*.004,dd,.40); g+=np.where((P>=0)|((dd[:,1]<0)&(V[:,1]<.4*-dd[:,1])),1-np.where(P>=0,np.minimum(Tt,.40),V[:,1]/np.maximum(-dd[:,1],1e-3)).clip(0,.40)/.40*.7,0)
    AO[k]=1-g/len(dirs)
# soften the shade a little across the sheet
G=AO.reshape(len(S),nx,nz_); G=(G+np.roll(G,1,1)+np.roll(G,-1,1)+np.roll(G,1,2)+np.roll(G,-1,2))/5; AO=G.reshape(len(S),-1); print('shade',round(time.time()-t0,1),AO.min().round(2),AO.mean().round(2))
A=np.concatenate([S.reshape(len(S),-1),AO*.25],1); mean=A.mean(0); fine=1+3.*np.exp(-((np.maximum(np.abs(F['X']-.17)-.16,0)[:,None])**2+np.maximum(np.abs(F['Z'])-.10,0)[None]**2)/.05**2).ravel(); wt=np.concatenate([np.repeat(fine,3),fine]); X=(A-mean)*wt; w,U=np.linalg.eigh(X@X.T); o=np.argsort(-w); U=U[:,o]; w=np.maximum(w[o],0)
for K in (24,32,40,48,56): B_=U[:,:K].T@X; E=((U[:,:K]@B_-X)/wt)[:,:3*n].reshape(len(S),n,3); e=np.linalg.norm(E,axis=2); print(K,'off by mm: typical',round(np.sqrt((e**2).mean())*1000,2),'worst 1%',round(np.percentile(e,99)*1000,1))
K=48; B_=U[:,:K].T@X; B_=B_/wt; sc=np.abs(B_).max(1)/127; q=np.round(B_/sc[:,None]).astype(np.int8); co=(U[:,:K]*sc[None]).astype(np.float32); R=co@q.astype(np.float32)+mean; e=np.linalg.norm((R-A)[:,:3*n].reshape(len(S),n,3),axis=2); ef=e[:,fine>3]; print('over the face',round(np.sqrt((ef**2).mean())*1000,2),'mm',round(np.percentile(ef,99)*1000,1)); print('after rounding',round(np.sqrt((e**2).mean())*1000,2),'mm',round(np.percentile(e,99)*1000,1))
lo=mean[:3*n].reshape(n,3).min(0); hi=mean[:3*n].reshape(n,3).max(0); mq=np.c_[np.round((mean[:3*n].reshape(n,3)-lo)/(hi-lo)*65535),np.round(mean[3*n:]/.25*65535)].clip(0,65535).astype(np.uint16)
blob=mq.tobytes()+co.tobytes()+q.tobytes(); J=dict(nx=nx,nz=nz_,k=K,f=len(S),lo=lo.round(5).tolist(),hi=hi.round(5).tolist(),clips=C,X=F['X'].round(4).tolist(),Z=F['Z'].round(4).tolist(),o=[0,mq.nbytes,mq.nbytes+co.nbytes],data=base64.b64encode(blob).decode()); json.dump(J,open(D+'cloth.json','w'),separators=(',',':')); print('bytes',len(blob),'file',os.path.getsize(D+'cloth.json')); np.savez(D+'cloth/packed.npz',R=R[:,:3*n].reshape(len(S),n,3).astype(np.float32),AO=(R[:,3*n:]/.25).astype(np.float32),T=T)
