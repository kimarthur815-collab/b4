# the head under the sheet, as a field of distances: holes for eyes and mouth are cut deeper, so that they show through the cloth
import sys; sys.path.insert(0,'/home/claude/work/mon'); from make import *
S=1.85
g=glb.read(D+'glb/crawler_rig.glb'); r,T=shares(g); I=weld(g['V'],g['I']); hb=g['world'][g['names'].index('Head')]; hp=hb[:3,3]; k=r['head'][I].mean(1)>.35; F=I[k]; V=(g['V']-hp)*S
lo=V[np.unique(F)].min(0)-.03; hi=V[np.unique(F)].max(0)+.03; h=.0048; n=np.ceil((hi-lo)/h).astype(int)+1; X=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*h for i in range(3)],indexing='ij'),-1).reshape(-1,3); print('grid',n,len(X))
s=tm(V,I); ins=np.zeros(len(X)); dirs=nz(np.array([[1,.35,.1],[.8,.6,-.3],[-.7,.7,.2],[.1,.9,.45],[.2,.85,-.5],[-.3,.5,.8],[-.2,.55,-.8]]))
for d in dirs:
    o=X.astype(np.float32).copy(); c=np.zeros(len(X),int); al=np.arange(len(X)); 
    for q in range(14):
        P,Tt,_,_=runs(s,o[al],np.repeat(d[None],len(al),0),9.); m=P>=0; c[al[m]]+=1; al2=al[m]; o[al2]+=(d*(Tt[m][:,None]+1e-4)).astype(np.float32); al=al2
        if not len(al): break
    ins+=c&1
ins=ins>=4; from scipy.spatial import cKDTree
C=V[F].mean(1); t=cKDTree(C); dist=np.full(len(X),9.)
for a in range(0,len(X),60000): _,_,d=nearest(V,F,X[a:a+60000]); dist[a:a+60000]=d
sd=np.where(ins,-dist,dist); import json
E=json.load(open(D+'bk/marks.json'))['crawler']; cut=lambda c,rad: rad-np.linalg.norm(X-c,axis=1)
ey=[(np.array(e)-hp)*S for e in E['eyes']]; mo_=(np.array(E['mouth'])-hp)*S; print('eyes',ey,'mouth',mo_)
for e in ey: sd=np.maximum(sd,cut(e+np.array([.010,0,0]),.0300))
q=(X-(mo_+np.array([.022,-.002,0])))/np.array([.066,.052,.032]); sd=np.maximum(sd,(1-np.linalg.norm(q,axis=1))*.032)
np.savez(D+'cloth/head.npz',sd=sd.astype(np.float32),n=n.astype(np.int32),lo=lo.astype(np.float32),h=h,mouth=(mo_+np.array([.01,0,0])).astype(np.float32),hp=hp); print('inside',ins.mean(),'range',sd.min(),sd.max())
