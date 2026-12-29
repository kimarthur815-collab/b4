# her shape: the loose strand and the lock before the temple are taken away, the nose stands out less, cheek and bodice are smooth again
import numpy as np; from scipy.sparse import coo_matrix,diags; from scipy.sparse.linalg import splu,spsolve
from geo_axis import *
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
d=np.load('raw.npz'); V,T,U=d['V'].astype(np.float64),d['T'],d['UL']
r=axis(V); z=V[:,2]; drop=((r<.0098)&(z>.7985)&(z<.900))[T].any(1); T,U=T[~drop],U[~drop]
_,k,inv=np.unique(np.round(V,5),axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); W=inv[T]; P=V[k].copy(); n=len(k)
e=np.r_[W[:,[0,1]],W[:,[1,2]],W[:,[2,0]]]; key=e[:,0].astype(np.int64)*n+e[:,1]; rev=e[:,1].astype(np.int64)*n+e[:,0]; b=e[~np.isin(key,rev)]; nx=dict(zip(b[:,1].tolist(),b[:,0].tolist())); used=set(); F=[]; N=[]
for a in list(nx):
    if a in used: continue
    q=[a]; used.add(a); c=nx[a]
    while c!=a and c in nx and c not in used: q.append(c); used.add(c); c=nx[c]
    if len(q)<3: continue
    m=n+len(N); N.append(P[q].mean(0)); F+=[[q[i],q[(i+1)%len(q)],m] for i in range(len(q))]
P=np.vstack([P,N]); n=len(P); W=np.vstack([W,np.array(F)]); U=np.concatenate([U,np.zeros((len(F),3,2),np.float32)])
e=np.r_[W[:,[0,1]],W[:,[1,2]],W[:,[2,0]]]; A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)).tocsr(); A=((A+A.T)>0).astype(float)
def skin(mu,free):
    # drawn tight between its edges. mu: how much a point stays where it was
    near=free|(np.asarray((A@free.astype(float))).ravel()>0); i=np.where(near)[0]; a=A[i][:,i]; g=np.asarray(a.sum(1)).ravel(); M=np.where(free[i],mu[i],1e6)+1e-7; Q=P.copy(); Q[i]=splu((diags(g+M)-a).tocsc()).solve(M[:,None]*P[i]); return Q
def fair(w,lam):
    # smoothed twice over, so that it goes on into what is around it without an edge
    i=np.where(w>0)[0]; a=A[i][:,i]; full=np.maximum(np.asarray(A[i].sum(1)).ravel(),1); L=diags(np.ones(len(i)))-diags(1/full)@a; rest=diags(1/full)@(A[i]@P)-diags(1/full)@(a@P[i]); K=diags(w[i]*lam)
    B=diags(np.ones(len(i)))+K@(L.T@L); rhs=P[i]+K@(L.T@rest); P[i]=splu(B.tocsc()).solve(rhs); return np.abs(rhs-P[i]).max()
r=axis(P); z=P[:,2]; mu=np.full(n,1e3)
lo=(r<.017)&(z>.760)&(z<.812); mu[lo]=(1.5*ss(.774,.760,z)**2+1e3*ss(.012,.017,r)**3)[lo]; P=skin(mu,mu<900)
# the lock: how far it stands out dwindles on its way down, until nothing is left of it
z=P[:,2]; r=axis(P); hi=(r<np.where(z<.95,.0135,.0195))&(z>.880)&(z<.990)&(P[:,0]>.030)&(P[:,1]<-.010); LOCK=np.zeros(n,np.float32); base=skin(np.where(hi,1e3*np.where(z<.95,ss(.0112,.0135,r),ss(.0145,.0195,r))**3,1e3),hi); k_=ss(.946,.984,z); LOCK[hi]=(np.linalg.norm(P-base,axis=1)*k_)[hi]; P=np.where(hi[:,None],base+(P-base)*k_[:,None],P)
# the nose: what stands out of the face there is counted from a skin drawn across it
m=(np.abs(P[:,1])<.02)&(P[:,2]>.865)&(P[:,2]<.915)&(P[:,0]>.05); q=P[m]; tip=q[np.argmax(q[:,0])]; y=P[:,1]-tip[1]; zt=P[:,2]-tip[2]; half=np.interp(zt,[-.014,-.008,.0,.02,.034],[.010,.0155,.0165,.0105,.008]); foot=(np.abs(y)<half)&(zt>-.013)&(zt<.034)&(P[:,0]>.035); base=skin(np.where(foot,0,1e3),foot); off=P-base; k_=np.interp(zt,[-.013,-.006,.004,.018,.034],[1,.72,.66,.80,1.]); f=foot.astype(float); P=base+off*np.where(foot,k_,1)[:,None]; f=np.exp(-((y)/.0145)**4)*ss(-.014,-.006,zt)*(1-ss(.016,.032,zt))*ss(.035,.05,P[:,0]); P[:,1]=tip[1]+y*(1-.10*f); print('nose stood out',off[foot,0].max().round(4),'now',(off[foot,0]*k_[foot]).max().round(4))
# the cheek, and the bodice under the wisps
z=P[:,2]; w=ss(-.062,-.050,P[:,1])*(1-ss(-.024,-.0175,P[:,1]))*ss(.862,.870,z)*(1-ss(.904,.912,z))*ss(.030,.040,P[:,0]); print('cheek',fair(w,3e3))
w=ss(-.054,-.047,P[:,1])*(1-ss(-.031,-.0255,P[:,1]))*ss(.895,.903,z)*(1-ss(.935,.950,z))*ss(.030,.038,P[:,0]); fair(w,6e2)
w=ss(-.086,-.076,P[:,1])*(1-ss(-.018,-.008,P[:,1]))*ss(.690,.705,z)*(1-ss(.764,.770,z))*(P[:,0]>.040); print('bodice',fair(w,2e3))
# small places where everything is crumpled are cut out and closed with a smooth cap
def cap(cy_,cz_,rad,rings=5):
    global P,W,U,n,A
    d_=np.hypot(P[:,1]-cy_,P[:,2]-cz_); c=(d_<rad)&(P[:,0]>.02); t=c[W].any(1); W,U=W[~t],U[~t]; e=np.r_[W[:,[0,1]],W[:,[1,2]],W[:,[2,0]]]; key=e[:,0].astype(np.int64)*n+e[:,1]; rev=e[:,1].astype(np.int64)*n+e[:,0]; b=e[~np.isin(key,rev)]; nx=dict(zip(b[:,1].tolist(),b[:,0].tolist())); a=b[0,1]; q=[int(a)]; x=nx[q[0]]
    while x!=q[0] and x in nx: q.append(x); x=nx[x]
    m=len(q); Q=P[q]; mid=Q.mean(0); nw=[Q*(1-k/rings)+mid*(k/rings) for k in range(1,rings)]+[mid[None]]; ids=[np.array(q)]+[n+(k-1)*m+np.arange(m) for k in range(1,rings)]; F=[]
    for k in range(rings-1): o,i_=ids[k],ids[k+1]; r_=np.roll(np.arange(m),-1); F+=np.stack([o,o[r_],i_[r_]],1).tolist()+np.stack([o,i_[r_],i_],1).tolist()
    o=ids[-1]; c_=n+(rings-1)*m; F+=[[o[k],o[(k+1)%m],c_] for k in range(m)]; P=np.vstack([P]+nw); n=len(P); F=np.array(F); W=np.vstack([W,F]); U=np.concatenate([U,np.zeros((len(F),3,2),np.float32)]); e=np.r_[W[:,[0,1]],W[:,[1,2]],W[:,[2,0]]]; A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)).tocsr(); A=((A+A.T)>0).astype(float)
    d_=np.hypot(P[:,1]-cy_,P[:,2]-cz_); w=(1-ss(rad*1.3,rad*2.2,d_))*(P[:,0]>.02); print('cap',m,len(F)); return w
for y_,z_,r_ in ((-.0315,.923,.0042),(-.066,.746,.0045),(-.047,.780,.0040),(-.0505,.7695,.0030)): w=cap(y_,z_,r_); fair(w,4e2)
np.savez('fix.npz',lock=LOCK if len(LOCK)==n else np.r_[LOCK,np.zeros(n-len(LOCK))].astype(np.float32),V=P.astype(np.float32),T=W.astype(np.int32),UL=U.astype(np.float32)); print(len(W))
