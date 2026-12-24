import numpy as np,cv2,sys; from bvh import *
S=.0254/.45; L=[('Hips','LeftUpLeg'),('LeftUpLeg','LeftLeg'),('LeftLeg','LeftFoot'),('LeftFoot','LeftToeBase'),('Hips','RightUpLeg'),('RightUpLeg','RightLeg'),('RightLeg','RightFoot'),('RightFoot','RightToeBase'),('Hips','Spine1'),('Spine1','Neck'),('Neck','Head'),('Spine1','LeftArm'),('LeftArm','LeftForeArm'),('LeftForeArm','LeftHand'),('Spine1','RightArm'),('RightArm','RightForeArm'),('RightForeArm','RightHand')]
_c={}
def get(n):
    if n not in _c: N,P,O,C,D,dt=load(f'/home/claude/box/mocap/{n}.bvh'); D=D[1::2]; R,X=fk(N,P,O,C,D); _c[n]=({q:i for i,q in enumerate(N)},R,X*S,N,P,O)
    return _c[n]
def strip(n,k,a=-24,b=36,st=5,mir=False):
    A,R,X=get(n)[:3]; r=X[k,A['RightArm']]-X[k,A['LeftArm']]; fr=range(max(0,k+a),min(len(X),k+b),st); H=230; W=170; img=np.full((H*2,W*len(fr),3),28,np.uint8)
    # forward: from the head of the stance before the punch
    k0=max(0,k-20); r=X[k0,A['RightUpLeg']]-X[k0,A['LeftUpLeg']]; f=np.cross([0,1,0],r); f/=np.linalg.norm(f); s=np.cross(f,[0,1,0]); c=X[k,A['Hips']]
    for q,i in enumerate(fr):
        for v in (0,1):
            for p,e in L:
                g=[]
                for j in (p,e): d=X[i,A[j]]-c; u=(d@f) if v==0 else (d@s); g.append((int(W*q+W/2+u*105),int(H*v+H-14-(X[i,A[j]][1])*125)))
                col=(90,120,255) if 'Left' in e else (255,170,70) if 'Right' in e else (220,220,220); cv2.line(img,g[0],g[1],col,2,cv2.LINE_AA)
        cv2.putText(img,str(i-k),(W*q+4,14),0,.42,(160,160,160),1)
    cv2.putText(img,f'{n} {k}',(4,H*2-6),0,.5,(120,255,120),1); return img
if __name__=='__main__':
    V=[strip(a.split(':')[0],int(a.split(':')[1])) for a in sys.argv[2:]]; w=max(v.shape[1] for v in V); cv2.imwrite(sys.argv[1],np.vstack([np.pad(v,((0,4),(0,w-v.shape[1]),(0,0))) for v in V]),[1,85])
