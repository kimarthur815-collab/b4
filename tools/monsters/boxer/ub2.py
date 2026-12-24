# his own colours on the light body, and the shade in the folds as it is when he stands, not as it was in the crouch
import ub1,glb,make,view,sys,pickle,numpy as np,cv2; from ub1 import *; from paint import look,ss,noise,mixc,lum,grey
D='/home/claude/work/mon/'; make.CFG['boxer']=(25500,4.8,1.75)
def mend(V,N,W,F):
    # a corner that took a place on the wrong thing (the chin instead of the glove) goes back to where its neighbours are
    E=np.unique(np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1),axis=0); nb=[[] for _ in V]
    for a,b in E: nb[a].append(b); nb[b].append(a)
    bad=set()
    for i,q in enumerate(nb):
        if q and np.median(np.linalg.norm(V[q]-V[i],axis=1))>.06 and np.median((W[q]*W[i]).sum(1)/np.maximum(np.linalg.norm(W[q],axis=1)*np.linalg.norm(W[i]),1e-9))<.4: bad.add(i)
    print('mended',len(bad)); V,N,W=V.copy(),N.copy(),W.copy()
    while bad:
        done=[i for i in bad if any(j not in bad for j in nb[i])]
        if not done: break
        new={i:[np.mean([Z[j] for j in nb[i] if j not in bad],0) for Z in(V,N,W)] for i in done}
        for i,(v,n,w) in new.items(): V[i]=v; N[i]=nz(n); W[i]=w/w.sum(); bad.discard(i)
    return V,N,W
# as in make.py, only that a corner may not take the surface that looks the other way for its own: his chin and his glove almost touch
from make import *
def low(m):
    f=f'{D}bk/{m}_low.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    os.makedirs(D+'bk',exist_ok=True); n,sh,sd=CFG[m]; g=glb.read(f'{D}glb/{m}_rig.glb'); r,T=shares(g); I=weld(g['V'],g['I']); h=seen(g['V'],I); I=I[spread(I,len(g['V']),h>=2,2)]; P=warp(g['V'],g,r,sh,sd); L,F=decimate(P,I,n); tr,bc,d=nearest(P,I,L,smooth_normals(L,F),.12); V=np.einsum('nk,nkj->nj',bc,g['V'][I[tr]]); Pw=np.einsum('nk,nkj->nj',bc,P[I[tr]]); W=np.einsum('nk,nkj->nj',bc,T[I[tr]]); N=smooth_normals(V,F); hn=nz(np.einsum('nk,nkj->nj',bc,g['N'][I[tr]])); V,hn,W=mend(V,hn,W,F); head=W[:,[g['names'].index('Head'),g['names'].index('HeadTop_End')]].sum(1)[F].mean(1)>.5
    # one part's sheet each
    out=[]
    for part in(0,1):
        f2=F[head if part==0 else ~head]; vm,ix,uv,info=unwrap(Pw,f2,1024); print(m,('head','body')[part],len(f2),'faces',info); out.append((vm,ix,uv/max(uv.max(),1.) if uv.max()>1.001 else uv,part))
    r=dict(V=V,N=hn,W=W,F=F,parts=out,names=g['names']); pickle.dump(r,open(f,'wb')); print(m,'ready',len(V)); return r
make.low=low
def shade(P):
    from scipy.spatial import cKDTree; from make import tm,runs,fill
    g=glb.read(D+'glb/boxer_rig.glb'); N,Y,_=stand(g); V,M=skin(g,N,Y); s=tm(V,g['I']); T=weights(g); X,W=g['world'][:,:3,3],g['world'][:,:3,:3]; t=cKDTree(g['V']); rn=np.random.default_rng(3)
    for p in P:
        ok=p['ok'].ravel(); y=np.where(ok)[0]; q=p['pos'].reshape(-1,3)[y].astype(float); n=nz(p['wn'].reshape(-1,3)[y].astype(float)); _,k=t.query(q,workers=-1); w=T[k]; a=np.zeros_like(q); b=np.zeros_like(q)
        for i in range(len(N)):
            m=w[:,i]>.002
            if m.any(): Q=N[i]@W[i].T; a[m]+=w[m,i:i+1]*((q[m]-X[i])@Q.T+Y[i]); b[m]+=w[m,i:i+1]*(n[m]@Q.T)
        b=nz(b); gg=np.zeros(len(y))
        for _ in range(40): d=nz(b*1.02+nz(rn.normal(size=(len(y),3)))); r_,t_,_,_=runs(s,a+b*.0016,d,.16); gg+=np.where(r_>=0,1-t_/.16,0.)
        o=np.ones(ok.size,np.float32); o[y]=1-gg/40; o=fill(o.reshape(*p['ok'].shape,1),p['ok'])[...,0]; p['ao']=cv2.GaussianBlur(o,(0,0),.9)
if __name__=='__main__':
    P=make.bake('boxer'); shade(P); pickle.dump(P,open(D+'bk/boxer_bake.pkl','wb')); out=[dict(col=p['col'],nor=p['nor'],ao=p['ao']) for p in P]
    for i,p in enumerate(P): cv2.imwrite(f'/tmp/ubc{i}.jpg',np.hstack([p['col'],np.repeat(p['ao'][...,None]*255,3,2),p['orm'],p['nor'][...,::-1]*127+127]).clip(0,255).astype(np.uint8))
