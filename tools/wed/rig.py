# bones, weights, and the arms brought together in front of her. from here on x is forward, y up, z to her right (as in the game)
import numpy as np
from scipy.sparse import coo_matrix,diags; from scipy.sparse.linalg import splu; from scipy.sparse.csgraph import connected_components as cc
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); un=lambda v:v/np.linalg.norm(v)
def G(v): v=np.asarray(v,float); return np.stack([v[...,0],v[...,2],-v[...,1]],-1)
d=np.load('l0.npz'); V,T=G(d['V']),d['T']; n=len(V); s=np.load('sheet.npz')['s']; sk=np.zeros(n,bool); sk[T[s].ravel()]=1; hair=np.load('hair.npz')['l']<95; hair&=~sk|(V[:,0]<0)
face=(V[:,1]>.862)&(V[:,0]>.03)&(np.abs(V[:,2])<.045); hair&=~face
SIDE={'Left':-1,'Right':1}; J=[('Hips',-1,(0,.60,0)),('Spine',0,(-.002,.635,0)),('Spine1',1,(-.004,.70,0)),('Spine2',2,(-.006,.765,0)),('Neck',3,(-.004,.835,0)),('Head',4,(.004,.872,0))]
arm={'Left':[(-.003,.803,-.098),(-.007,.668,-.131),(.018,.572,-.180),(.035,.536,-.221),(.038,.514,-.240),(.024,.488,-.241)],'Right':[(-.003,.803,.104),(-.008,.668,.137),(.018,.572,.190),(.035,.536,.229),(.036,.514,.248),(.024,.487,.250)]}
for S in SIDE:
    b=len(J); a=arm[S]; J+=[(S+'Shoulder',3,(0,.812,.045*SIDE[S])),(S+'Arm',b,a[0]),(S+'ForeArm',b+1,a[1]),(S+'Hand',b+2,a[2]),(S+'HandMiddle1',b+3,a[3]),(S+'HandMiddle2',b+4,a[4])]
for S in SIDE: b=len(J); z=.045*SIDE[S]; J+=[(S+'UpLeg',0,(0,.56,z)),(S+'Leg',b,(.01,.30,z)),(S+'Foot',b+1,(0,.05,z)),(S+'ToeBase',b+2,(.07,.02,z))]
for k in range(8): a=k*np.pi/4; J.append((f'Skirt{k}',0,(.03*np.cos(a),.60,.05*np.sin(a))))
J+=[('Hair1',4,(-.05,.80,0)),('Hair2',len(J),(-.07,.66,0)),('HairF',4,(.045,.80,-.045))]
N=[j[0] for j in J]; par=[j[1] for j in J]; P=np.array([j[2] for j in J],float); at={k:i for i,k in enumerate(N)}; m=len(N); W=np.zeros((n,m)); x,y,z=V.T
E=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr(); A=((A+A.T)>0).astype(float)
def bands(y,B): # B: [(bone, from height)] upwards, each flows into the next
    w=np.zeros((len(y),m)); 
    for i,(b,h,k) in enumerate(B): w[:,at[b]]=ss(h-k,h+k,y) if i else 1
    for i in range(len(B)-1): w[:,at[B[i][0]]]*=1-w[:,at[B[i+1][0]]]
    for i in range(len(B)-1,0,-1):
        for q in range(i-1): w[:,at[B[q][0]]]*=1-w[:,at[B[i][0]]]
    return w/w.sum(1,keepdims=True)
core=bands(y,[('Hips',0,.01),('Spine',.642,.018),('Spine1',.70,.03),('Spine2',.765,.03),('Neck',.842,.018),('Head',.868,.016)])
# arms: what is cut off from the trunk under the armpit
free=~hair&~sk; low=free&(y<.772)&(np.abs(z)>.082); g=cc(A[low][:,low],False)[1]; k=np.where(low)[0]; arms=np.zeros(n)
for S,q in SIDE.items():
    hand=k[np.argmax(z[k]*q-(y[k]-.5)*2)]; h=hand; p=k[(g==g[k==h][0])&(z[k]*q>0)]; arms[p]=q; print(S,'arm',len(p),V[p].min(0).round(3),V[p].max(0).round(3))
def along(S):
    a=np.array(arm[S]); w=np.zeros((n,m)); seg=['Arm','ForeArm','Hand','HandMiddle1','HandMiddle2']; best=np.full(n,9.); t=np.zeros(n)
    for i in range(5): u=a[i+1]-a[i]; r=np.clip(((V-a[i])@u)/(u@u),0,1); d=np.linalg.norm(V-a[i]-r[:,None]*u,axis=1); c=d<best; t[c]=(i+r)[c]; best[c]=d[c]
    for i in range(5): up=ss(i-[0,.16,.10,.22,.3][i],i+[0,.16,.10,.22,.3][i]+1e-6,t) if i else 1; dn=1-ss(i+1-[.16,.10,.22,.3][i],i+1+[.16,.10,.22,.3][i],t) if i<4 else 1; w[:,at[S+seg[i]]]=up*dn
    th=(x>.045)&(np.abs(z)<.232)&(y<.56)&(y>.505); w[th&(t>2.2)]=0; w[th&(t>2.2),at[S+'Hand']]=1 # the thumb stays with the palm
    return w/w.sum(1,keepdims=True)
fix=np.zeros(n,bool)
for S,q in SIDE.items(): p=arms==q; W[p]=along(S)[p]; fix|=p
c=free&(arms==0)&((np.abs(z)<.060)|(y<.72)|(y>.835)); W[c]=core[c]; fix|=c; rest=free&~fix; near=rest|(np.asarray(A@rest.astype(float)).ravel()>0)&free; i=np.where(near)[0]; a=A[i][:,i]; D=np.asarray(a.sum(1)).ravel(); M=np.where(rest[i],1e-6,1e6); W[i]=splu((diags(D+M)-a).tocsc()).solve(M[:,None]*W[i])
# the skirt: from the waist down eight ways round, more the further down
f=ss(.62,.30,y)*.9; ang=np.arctan2(z,x)
for q in range(8): e=np.abs((ang-q*np.pi/4+np.pi)%(2*np.pi)-np.pi)/(np.pi/4); W[sk,at[f'Skirt{q}']]=(np.clip(1-e,0,1)*f)[sk]
W[sk,0]=(1-f)[sk]; 
# hair: with the head above, then on the back, then free
B=bands(y,[('Hair2',0,.01),('Hair1',.655,.07),('Spine2',.785,.035),('Head',.856,.030)]); fr=(x>.012)&(z<-.02)&(y<.86); B2=bands(y,[('HairF',0,.01),('Spine2',.795,.03),('Head',.862,.030)]); W[hair]=np.where(fr[hair][:,None],B2[hair],B[hair]); W=np.clip(W,0,None); W/=W.sum(1,keepdims=True)
# ---------- the arms come forward
def rot(ax,g): ax=un(np.asarray(ax,float)); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(g)*K+(1-np.cos(g))*K@K
def arc(a,b): a,b=un(a),un(b); c=np.cross(a,b); return rot(c,np.arccos(np.clip(a@b,-1,1))) if np.linalg.norm(c)>1e-9 else np.eye(3)
R=np.tile(np.eye(3),(m,1,1)); X=P.copy()
def fk():
    for i in range(m):
        if par[i]>=0: X[i]=X[par[i]]+Rw[par[i]]@(P[i]-P[par[i]]); Rw[i]=Rw[par[i]]@R[i]
Rw=np.tile(np.eye(3),(m,1,1)); fk()
def spin(b,t): i=at[b]; p=Rw[par[i]]; R[i]=p.T@t@Rw[i]; fk()
HOLD=np.array([.142,.640,.0])
for S,q in SIDE.items():
    tgt=HOLD+np.array([-.020,.006 if q<0 else -.022,.037*q]); a,b,c=(X[at[S+k]].copy() for k in ('Arm','ForeArm','Hand')); l1,l2=np.linalg.norm(b-a),np.linalg.norm(c-b); v=tgt-a; D_=np.linalg.norm(v); print(S,'reach',round(D_,3),'of',round(l1+l2,3)); D_=min(D_,(l1+l2)*.995); u=un(v); pole=np.array([-.35,-.6,.75*q]); p=un(pole-u*(pole@u)); ca=(l1*l1+D_*D_-l2*l2)/(2*l1*D_); e=a+u*l1*ca+p*l1*np.sqrt(1-ca*ca); spin(S+'Arm',arc(b-a,e-a)); w=X[at[S+'Hand']]-X[at[S+'ForeArm']]; spin(S+'ForeArm',arc(w,a+u*D_-e))
    # the hand goes on across the front, its back outwards, the fingers close round the stems
    H=X[at[S+'HandMiddle1']]-X[at[S+'Hand']]; spin(S+'Hand',arc(H,np.array([.42,-.10,-.62*q]))); H=un(X[at[S+'HandMiddle1']]-X[at[S+'Hand']]); th=[i for i in range(n) if arms[i]==q and x[i]>.055 and y[i]<.53]; tv=(V[th].mean(0)-P[at[S+'Hand']]); tv=Rw[at[S+'Hand']]@tv; tv=un(tv-H*(tv@H)); up=np.array([.25,1.,0]); up=un(up-H*(up@H)); g=np.arctan2(np.cross(tv,up)@H,tv@up); spin(S+'ForeArm',rot(un(X[at[S+'Hand']]-X[at[S+'ForeArm']]),g*.45)); H=un(X[at[S+'HandMiddle1']]-X[at[S+'Hand']]); tv=Rw[at[S+'Hand']]@(V[th].mean(0)-P[at[S+'Hand']]); tv=un(tv-H*(tv@H)); up=np.array([.25,1.,0]); up=un(up-H*(up@H)); g=np.arctan2(np.cross(tv,up)@H,tv@up); spin(S+'Hand',rot(H,g)); print(S,'turned',round(np.degrees(g)))
    k_=un(np.cross(H,[0,1.,0]))*0+np.array([0,1.,0]); spin(S+'HandMiddle1',rot(k_,.75*q)); spin(S+'HandMiddle2',rot(k_,.95*q))
O=np.einsum('nb,bij,nbj->ni',W,Rw,V[:,None]-P[None])+W@X
np.savez('rig.npz',V=O,T=T,W=W,P=X,par=np.array(par),names=np.array(N),hair=hair,sk=sk,V0=V,W0=W); print('bones',m,'hands',X[at['LeftHand']].round(3),X[at['RightHand']].round(3))
