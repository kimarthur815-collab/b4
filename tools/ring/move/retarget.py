# recorded boxing -> the bones of those who live down here. writes m/d/moves.json
import numpy as np,json,base64,sys; from strip import get; from bvh import *
REPO='/home/claude/b4-no-exit/m/d/'
def qm(q): x,y,z,w=np.moveaxis(np.asarray(q,float),-1,0); return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(np.shape(q)[:-1]+(3,3))
def mq(M):
    M=np.asarray(M); t=np.trace(M,axis1=-2,axis2=-1); q=np.zeros(M.shape[:-2]+(4,)); 
    c=np.stack([M[...,0,0],M[...,1,1],M[...,2,2],t],-1); k=np.argmax(c,-1)
    for i in np.ndindex(k.shape):
        m=M[i]; 
        if k[i]==3: s=np.sqrt(max(t[i]+1,1e-9))*2; q[i]=[(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4]
        elif k[i]==0: s=np.sqrt(max(1+m[0,0]-m[1,1]-m[2,2],1e-9))*2; q[i]=[s/4,(m[0,1]+m[1,0])/s,(m[0,2]+m[2,0])/s,(m[2,1]-m[1,2])/s]
        elif k[i]==1: s=np.sqrt(max(1+m[1,1]-m[0,0]-m[2,2],1e-9))*2; q[i]=[(m[0,1]+m[1,0])/s,s/4,(m[1,2]+m[2,1])/s,(m[0,2]-m[2,0])/s]
        else: s=np.sqrt(max(1+m[2,2]-m[0,0]-m[1,1],1e-9))*2; q[i]=[(m[0,2]+m[2,0])/s,(m[1,2]+m[2,1])/s,s/4,(m[1,0]-m[0,1])/s]
    return q
un=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def arc(a,b):
    a,b=un(np.array(a,float)),un(np.array(b,float)); v=np.cross(a,b); c=a@b; 
    if c<-.9999: return np.diag([-1,1,-1.])
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
C=np.array([[0,0,1],[0,1,0],[-1,0,0.]])   # the recorded one looks along +z, ours along +x
MAP={'Hips':'Hips','Spine':'LowerBack','Spine1':'Spine','Spine2':'Spine1','Neck':'Neck','Head':'Head'}; KID={}
for s in ('Left','Right'):
    for a in ('Shoulder','Arm','ForeArm','Hand','UpLeg','Leg','Foot','ToeBase'): MAP[s+a]=s+a
    KID.update({s+'Shoulder':s+'Arm',s+'Arm':s+'ForeArm',s+'ForeArm':s+'Hand',s+'UpLeg':s+'Leg',s+'Leg':s+'Foot',s+'Foot':s+'ToeBase'})
def rig(file,name):
    J=json.load(open(REPO+file)); m=J['figs'][name]; B=m['bones']; at={b:i for i,b in enumerate(B)}; par=m['par']; q=np.array(m['rest'],float).reshape(-1,4); off=np.array(m['off'],float).reshape(-1,3); W=np.zeros((len(B),3,3)); X=np.zeros((len(B),3))
    for i in range(len(B)): L=qm(q[i]); p=par[i]; W[i]=L if p<0 else W[p]@L; X[i]=off[i] if p<0 else X[p]+W[p]@off[i]
    return dict(B=B,at=at,par=par,q=q,off=off,W=W,X=X,nb=m.get('nb') or len(B)-(1 if 'Jaw' in at else 0),name=name)
def clip(G,n,a,b,mir=False,head=None,step=2,rate=60,loop=False,hit=None):
    A,R,X,N,P,O=get(n); fr=np.arange(a,b+(1 if not loop else 0),step); Rs=R[fr].copy(); Xs=X[fr].copy(); Ox=O.copy()
    sw=lambda s:s.replace('Left','@').replace('Right','Left').replace('@','Right') if mir else s
    if mir: M_=np.diag([-1.,1,1]); Rs=M_@Rs@M_; Xs=Xs*[-1,1,1]; Ox=Ox*[-1,1,1]
    ix=lambda s:A[sw(s)]
    # which way he is boxing
    d=head; 
    if d is None: c=(Xs[:,ix('LeftArm')]+Xs[:,ix('RightArm')])/2; f=(Xs[:,ix('LeftHand')]+Xs[:,ix('RightHand')])/2-c; d=np.arctan2(f[:,0].mean(),f[:,2].mean())
    elif isinstance(d,tuple): s,k=d; k=(k-a)//step; c=(Xs[k,ix('LeftArm')]+Xs[k,ix('RightArm')])/2; f=Xs[k,ix(s+'Hand')]-c; d=np.arctan2(f[0],f[2])
    c,s=np.cos(-d),np.sin(-d); Y=np.array([[c,0,s],[0,1,0],[-s,0,c]]); Rs=Y@Rs; Xs=Xs@Y.T
    F=len(fr); nb=G['nb']; Wt=np.zeros((F,len(G['B']),3,3)); Q=np.zeros((F,nb,4)); par=G['par']
    for i,bn in enumerate(G['B']):
        p=par[i]
        if bn in MAP and bn not in ():
            sr=Rs[:,ix(MAP[bn])]; Al=np.eye(3)
            if bn in KID: dt=G['X'][G['at'][KID[bn]]]-G['X'][i]; ds=C@Ox[ix(KID[bn])]; Al=arc(dt,ds)
            elif bn.endswith('Hand'): k=G['at'][bn+'Middle1']; dt=G['X'][k]-G['X'][i]; ds=C@Ox[ix(MAP[bn])]; Al=arc(dt,ds)
            elif bn.endswith('ToeBase'): Al=np.eye(3)
            Wt[:,i]=(C@sr@C.T)@Al@G['W'][i]
        else: L=qm(G['q'][i]); Wt[:,i]=L if p<0 else Wt[:,p]@L
    for i in range(nb): p=par[i]; Q[:,i]=mq(Wt[:,i] if p<0 else np.swapaxes(Wt[:,p],-1,-2)@Wt[:,i])
    # hips: how high and where, in the size of ours
    leg=lambda X_,a_:np.linalg.norm(X_[a_('LeftUpLeg')]-X_[a_('LeftLeg')])+np.linalg.norm(X_[a_('LeftLeg')]-X_[a_('LeftFoot')]); lt=leg(G['X'],lambda s:G['at'][s]); ls=leg(Xs[0],ix); k=lt/ls; h=(Xs[:,ix('Hips')])@C.T; floor=min(X[:,A['LeftToeBase'],1].min(),X[:,A['RightToeBase'],1].min()); 
    H=h*k; H[:,1]=(h[:,1]-floor)*k+(G['X'][G['at']['LeftToeBase']][1])*0; t=np.linspace(0,1,F)[:,None]; H[:,[0,2]]-=H[0,[0,2]]
    if loop: H[:,[0,2]]-=H[-1,[0,2]]*t
    else: H[:,[0,2]]-=H[-1,[0,2]]*t
    if loop: # the end runs into the beginning
        n_=6; 
        for j in range(n_):
            w=(j+1)/(n_+1)*.5; e=F-n_+j; g=j  # the last pictures lean towards the first
            A0=Q[e]; B0=Q[0]; s_=np.sign((A0*B0).sum(-1,keepdims=True)); Q[e]=un(A0*(1-w*2*.5)+s_*B0*w*2*.5); H[e]=H[e]*(1-w)+H[0]*w
    for j in range(1,F): s_=np.sign((Q[j]*Q[j-1]).sum(-1,keepdims=True)); s_[s_==0]=1; Q[j]*=s_
    return dict(Q=Q,P=H,f=F,d=(F if loop else F-1)*step/rate,loop=loop,hit=None if hit is None else (hit-a)/rate)
CL={'stance':('13_17',2041,2201,dict(loop=True)),'jab':('14_02',318,370,dict(mir=True,head=('Left',341),hit=341)),'cross':('14_02',358,404,dict(mir=True,head=('Right',379),hit=379)),'hook':('15_13',3832,3912,dict(head=('Left',3882),hit=3879)),'upper':('15_13',349,428,dict(mir=True,head=('Left',398),hit=394)),'over':('14_01',1436,1494,dict(mir=True,head=('Right',1459),hit=1459))}
if __name__=='__main__':
    blob=b''; out={}
    for file,name in [('mon.json','guard'),('mon.json','long'),('me.json','me')]:
        G=rig(file,name); out[name]={}
        for c,(n,a,b,o) in CL.items():
            if name=='me' and c!='stance': continue
            r=clip(G,n,a,b,**o); q=np.round(r['Q']*32767).astype('<i2').tobytes(); o0=len(blob); blob+=q; blob+=b'\0'*(-len(blob)%4); p0=len(blob); blob+=r['P'].astype('<f4').tobytes(); out[name][c]={'o':o0,'p':p0,'f':r['f'],'d':round(r['d'],4),'loop':r['loop'],**({'hit':round(r['hit'],3)} if r['hit'] else {})}; print(name,c,out[name][c],'hips',r['P'].min(0).round(3),r['P'].max(0).round(3))
    json.dump({'clips':out,'data':base64.b64encode(blob).decode()},open(REPO+'moves.json','w')); print(len(blob)//1024,'KB')
