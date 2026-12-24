# bones, light shapes and movements of the boxer he made -> m/d/boxer.json
import sys,json,base64,os,numpy as np; sys.path.insert(0,'/home/claude/work/mon'); import ub1,ub2,glb; from ub1 import *; from packmon import *; import packmon
from scipy.spatial.transform import Rotation as Ro
REPO='/home/claude/b4-no-exit/m/'; packmon.CLIPS['boxer']={}; EYE_['boxer']={}
B=bytearray(); F=figure('boxer',B); F['id']=5.5; g=glb.read(D+'glb/boxer_rig.glb'); N,Y,A=stand(g); n=g['names']; at={k:i for i,k in enumerate(n)}; bn=F['bones']; par=F['par']; X=g['world'][:,:3,3]; W=g['world'][:,:3,:3]
# at rest he stands; the crouch stays only in the numbers that lead from the skin to the bones
rest=[]; off=np.array(F['off']).reshape(-1,3)
for i,k in enumerate(bn): p=par[i]; rest.append((Ro.from_matrix(N[at[k]]) if p<0 else Ro.from_matrix(N[at[bn[p]]]).inv()*Ro.from_matrix(N[at[k]])).as_quat())
off[0]=Y[at['Hips']]*[0,1,0]; V,M=skin(g,N,Y)
# the fingers carry nothing: they only say which way the glove points and where its back is
for S in('Left','Right'):
    h=at[S+'Hand']; e=at[S+'ForeArm']; d=nz(X[h]-X[e]); w=W[h].T; b=ub1.WR[S]['ball']; o=nz(b-d*(b@d)); sd=np.cross(d,o)
    for i,k in enumerate(bn):
        if not k.startswith(S+'Hand') or k==S+'Hand': continue
        j=int(k[-1]); f=k[len(S+'Hand'):-1]; c=dict(Index=.02,Middle=.007,Ring=-.007,Pinky=-.02,Thumb=.03)[f]*(1 if S=='Left' else -1); off[i]=w@(d*(.05 if j==1 else .02)+sd*(c if j==1 else 0))
# and one of them sits in the middle of the fist: with that place he aims
for S in('Left','Right'):
    h=at[S+'Hand']; w=W[h].T; i,j=bn.index(S+'HandMiddle1'),bn.index(S+'HandMiddle2'); off[j]=w@ub1.WR[S]['ball']-off[i]
F['rest']=np.round(rest,6).ravel().tolist(); F['off']=np.round(off,6).ravel().tolist()
# eyes: the two white spots
F['eye']=np.round(A['Head']@ub1.BETWEEN*[1,1,0],4).tolist(); F['skull']=[.048,.020,0]; F['gloved']=round(float(np.mean([ub1.WR[s]['length'] for s in('Left','Right')])),4); F['ball']=round(float(np.mean([np.linalg.norm(ub1.WR[s]['ball']) for s in('Left','Right')])),4); print('eye',F['eye'],'glove',F['gloved'],'ball',F['ball'])
def save(): json.dump(dict(figs=dict(boxer=F),data=base64.b64encode(bytes(B)).decode(),tex=dict(a='x/m4.json',p='x/tm4.json')),open(REPO+'d/boxer.json','w'),separators=(',',':'))
save(); sys.path.insert(0,'/home/claude/box/move'); os.chdir('/home/claude/box/move'); import retarget as rt; from strip import get
G=rt.rig('boxer.json','boxer'); G['nb']=len(G['B'])
src=open('/home/claude/work/mon/boxer3.py').read(); exec(src[src.index('def loop_('):src.index("for c,(n,a,b,o) in rt.CL.items()")])
def arms(r,down,out,ahead,always=False):
    # his gloves are bigger and his arms longer than those of the one who was recorded: hands lower and further apart, but not at the end of a blow
    R=Ro; Q,P=r['Q'],r['P']; ix={k:i for i,k in enumerate(G['B'])}; nb=len(G['B']); par=G['par']; off_=G['off']; f=len(Q); W_=[None]*nb; X_=[None]*nb
    for i in range(nb):
        q=R.from_quat(Q[:,i]); p=par[i]; W_[i]=q if p<0 else W_[p]*q; X_[i]=P.copy() if p<0 else X_[p]+W_[p].apply(off_[i])
    for S,sd in(('Left',-1),('Right',1)):
        a,e,h=ix[S+'Arm'],ix[S+'ForeArm'],ix[S+'Hand']; A,E,H=X_[a],X_[e],X_[h]; l1=np.linalg.norm(E-A,axis=1); l2=np.linalg.norm(H-E,axis=1); ext=np.linalg.norm(H-A,axis=1)/(l1+l2); w=np.ones(f) if always else 1-ss(.74,.95,ext); T_=H+w[:,None]*np.array([ahead,-down,sd*out]); v=T_-A; d=np.linalg.norm(v,axis=1); n1=v/d[:,None]; d=np.clip(d,abs(l1-l2)*1.05,(l1+l2)*.995); pole=E-A; pole=pole-n1*np.sum(pole*n1,1,keepdims=True); pole=nz(pole+np.array([-.02,-.05,sd*.02])); pole=nz(pole-n1*np.sum(pole*n1,1,keepdims=True)); ca=np.clip((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1); E2=A+n1*(l1*ca)[:,None]+pole*(l1*np.sqrt(1-ca*ca))[:,None]; T2=A+n1*d[:,None]
        for t in range(f):
            r1=R.from_matrix(ub1.arc(E[t]-A[t],E2[t]-A[t])); wa=r1*W_[a][t]; E3=E2[t]; h3=E3+r1.apply(H[t]-E[t]); r2=R.from_matrix(ub1.arc(h3-E3,T2[t]-E3)); we=r2*r1*W_[e][t]; Q[t,a]=(W_[par[a]][t].inv()*wa).as_quat(); Q[t,e]=(wa.inv()*we).as_quat()
        for t in range(1,f):
            for j in(a,e):
                if Q[t,j]@Q[t-1,j]<0: Q[t,j]*=-1
    return r
for c,(n_,a,b,o) in rt.CL.items(): add('b-'+c,arms(rt.clip(G,n_,a,b,**o),.062,.026,.020))
leg=lambda X_,a_:np.linalg.norm(X_[a_('LeftUpLeg')]-X_[a_('LeftLeg')])+np.linalg.norm(X_[a_('LeftLeg')]-X_[a_('LeftFoot')])
for k,n_,a,b,lo,hi,st in(('patrol','07_01',20,400,55,90,0),('run','09_01',10,200,34,56,0),('look','40_10',60,1400,150,330,3)):
    i,j,sp,hd=loop_(n_,a,b,lo,hi,st); A_,R_,X_=get(n_)[:3]; l_=(X_[i:j,A_['LeftUpLeg']]-X_[i:j,A_['RightUpLeg']]).mean(0); r=rt.clip(G,n_,i,j,head=hd if not st else float(np.arctan2(-l_[2],l_[0])),loop=True); r=arms(r,0,.055,.02,True); kk=leg(G['X'],lambda s:G['at'][s])/leg(X_[i],lambda s:A_[s]); add(k,r,sp*kk)
save(); print('KB',len(B)//1024,os.path.getsize(REPO+'d/boxer.json')//1024)
