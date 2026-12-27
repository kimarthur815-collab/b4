# finds how the fingers close around a round bar: every phalanx just touches it
from make_palm import *
from scipy.optimize import minimize
V,T,F,FT=load(); J={k:V[np.array(v)].mean(0) for k,v in SK['joints'].items()}
use=np.zeros(len(V),bool); WB={}
for b in CHAIN:
    for v,w in WT.get(b,[]): use[v]=True; WB.setdefault(b,{})[v]=w
ids=np.nonzero(use)[0]; mp=-np.ones(len(V),int); mp[ids]=np.arange(len(ids)); Vs=V[ids]; 
WTs={b:[(int(mp[v]),w) for v,w in WT.get(b,[]) if mp[v]>=0] for b in list(CHAIN)+[x+S for x in ('upperarm01','upperarm02','shoulder01')]}
import build; WTfull=build.WT; import make_palm; build.WT=WTs
W0=np.zeros((len(ids),len(CHAIN)))
for i,b in enumerate(CHAIN):
    for v,w in WTs.get(b,[]): W0[v,i]+=w
main=np.array(CHAIN)[W0.argmax(1)]
_,Jr,ax0,_=build.pose(Vs,J,{}); build.WT=WTfull; wr0=J['wrist'+S+'____head']; el=J['lowerarm01'+S+'____head']
wr,B=frame(Jr,ax0[2])
def go(P):
    build.WT=WTs; O,Jp,ax,W=build.pose(Vs,J,P); build.WT=WTfull; return (O-wr)@B.T*1000,{k:(v-wr)@B.T*1000 for k,v in Jp.items()}
def dist(X,P0,A,r):
    d=X-P0; h=d@A; return np.linalg.norm(d-h[:,None]*A,axis=1)-r,h
if __name__=='__main__':
    X,Jq=go({}); palm=np.array([m.startswith('metacarpal') or m.startswith('wrist') or m.endswith('-1.L') for m in main])
    for x,y in ((-35,104),(-20,97),(0,88),(20,79),(32,73)):
        m=palm&(np.abs(X[:,0]-x)<9)&(np.abs(X[:,1]-y)<9); print(x,y,'skin z',X[m][:,2].max().round(1) if m.any() else None,'back',X[m][:,2].min().round(1))
