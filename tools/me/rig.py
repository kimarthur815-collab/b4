# the skeleton and the movements of the one on patrol: mine has the same bones, so it can walk like him
import json,base64,numpy as np
from scipy.spatial.transform import Rotation as Ro
J=json.load(open('/home/claude/b4-no-exit/m/d/mon.json')); B=base64.b64decode(J['data']); g=J['figs']['guard']
N=g['bones']; P=g['par']; OFF=np.array(g['off']).reshape(-1,3); REST=np.array(g['rest']).reshape(-1,4); at={n:i for i,n in enumerate(N)}
def clip(k):
    c=g['clips'][k]; R=np.frombuffer(B,'<i2',c['f']*len(N)*4,c['o']).reshape(c['f'],-1,4)/32767.; T=np.frombuffer(B,'<f4',c['f']*3,c['p']).reshape(-1,3); return R/np.linalg.norm(R,axis=-1,keepdims=True),T,c
def fk(q,h,off=OFF):
    W=[None]*len(N); X=np.zeros((len(N),3))
    for i,p in enumerate(P):
        r=Ro.from_quat(q[i])
        if p<0: W[i]=r; X[i]=h
        else: W[i]=W[p]*r; X[i]=X[p]+W[p].apply(off[i])
    return W,X
def frame(k,t):
    R,T,c=clip(k); f=t/c['d']*(c['f'] if c['loop'] else c['f']-1); a=int(f)%c['f']; return R[a],T[a]
if __name__=='__main__':
    W,X=fk(REST,OFF[0]); print('rest'); 
    for n in ('Hips','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','LeftHandMiddle1','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase'): print(n,X[at[n]].round(3))
    for k,t in (('look',1.5),('look',0),('patrol',.4),('walk',.3)):
        q,h=frame(k,t); W,X=fk(q,h); print(k,t); 
        for n in ('Hips','Spine2','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','LeftHandMiddle1','LeftHandIndex1','LeftHandPinky1','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightFoot'): print('  ',n,X[at[n]].round(3))
