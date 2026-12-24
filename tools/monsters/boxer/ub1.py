# the boxer he made himself (Tripo, mixamo bones, frozen in a deep crouch) -> a body that can be moved.
# the bones know only the crouch. here every bone gets the turn that would bring it into a plain stand: from the way the limbs lie and the way knees and elbows bend
import sys; sys.path.insert(0,'/home/claude/work/mon'); import glb,numpy as np
nz=lambda a:np.asarray(a,float)/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
R0=np.array([[0,0,1],[0,1,0],[-1,0,0.]])   # he looks along +z, ours along +x
_r=glb.read; SIZE=.7716; HUNCH=.45; NECK=.45; FACE=np.array([.86,-.45,-.24]); EYES=np.array([-.005,.018,-.043]); BETWEEN=np.array([.066,-.0316,-.0118]) # in the crouch: where the face looks, from his right eye to his left one, from the joint to between the eyes
def frame(d,s): d=nz(d); s=nz(s-d*(s@d)); return np.stack([d,s,np.cross(d,s)],1)
def arc(a,b):
    a,b=nz(a),nz(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def read(p):
    g=_r(p); 
    if 'boxer' not in p: return g
    n=g['names']; at={k:i for i,k in enumerate(n)}; g['V']=g['V'].astype(float)@R0.T*SIZE; g['N']=nz(g['N'].astype(float)@R0.T); W=np.repeat(np.eye(4)[None],len(n),0)
    for i in range(len(n)): r=g['world'][i][:3,:3]; r=r/np.linalg.norm(r,axis=0); W[i,:3,:3]=R0@r; W[i,:3,3]=R0@g['world'][i][:3,3]*SIZE
    g['world']=W; J=g['J'].copy()
    for s in('Left','Right'):       # the gloves are one piece: everything that hangs on a finger hangs on the hand
        for i,k in enumerate(n):
            if k.startswith(s+'Hand') and k!=s+'Hand': J[J==i]=at[s+'Hand']
    g['J']=J; cuffs(g); return g
WR={}
def cuffs(g):
    # where the glove begins on the arm: from there on nothing bends, and that is where his wrist is
    import view; n=g['names']; at={k:i for i,k in enumerate(n)}; T=weights(g); X=g['world'][:,:3,3]; c=view.samp(g['im']['col'],g['U']); red=(c[:,2]>c[:,1]*2.4)&(c[:,2]>50)
    for s in('Left','Right'):
        e,h=at[s+'ForeArm'],at[s+'Hand']; d=nz(X[h]-X[e]); own=T[:,e]+T[:,h]+T[:,at[s+'Arm']]>.6; t=(g['V']-X[e])@d; r=np.linalg.norm((g['V']-X[e])-t[:,None]*d,axis=1); k=own&red&(t>.05*SIZE)&(r<.14*SIZE); t0=float(np.percentile(t[k],.4)); w=t0+.010*SIZE; g['world'][h][:3,3]=X[e]+d*w; far=float(t[k].max()); c0=((g['V'][k&(t>t0+.55*(far-t0))]-X[e]).mean(0)-d*w); WR[s]=dict(cuff=t0,wrist=w,tip=far,length=far-w,ball=c0)
        k=own&(t>t0-.004*SIZE); J,W=g['J'],g['W']; a=np.clip((t-(t0-.004*SIZE))/(.010*SIZE),0,1)
        i=np.where(k)[0]; Tn=np.zeros((len(i),2)); J[i]=0; W[i]=0; J[i,0]=h; W[i,0]=a[i]; J[i,1]=e; W[i,1]=1-a[i]
    g['J'],g['W']=J,W
glb.read=read
def weights(g):
    T=np.zeros((len(g['V']),len(g['names'])))
    for k in range(4): np.add.at(T,(np.arange(len(T)),g['J'][:,k]),g['W'][:,k])
    return T/T.sum(1,keepdims=True)
def stand(g,talk=False):
    n=g['names']; at={k:i for i,k in enumerate(n)}; X=g['world'][:,:3,3]; W=g['world'][:,:3,:3]; T=weights(g); A={}; F,U,L=np.eye(3)[0],np.eye(3)[1],-np.eye(3)[2]
    hip=nz(X[at['LeftUpLeg']]-X[at['RightUpLeg']]); sh=nz(X[at['LeftArm']]-X[at['RightArm']]); A['Hips']=frame(U,L)@frame(U,hip).T
    A['Hips']=np.stack([U,L,np.cross(U,L)],1)@np.stack([nz(U-hip*(U@hip)),hip,np.cross(nz(U-hip*(U@hip)),hip)],1).T
    for b,c,t in(('Spine','Spine1',.25),('Spine1','Spine2',.6),('Spine2','Neck',1.)):
        d=nz(X[at[c]]-X[at[b]]); s=nz(hip*(1-t)+sh*t); s=nz(s-d*(s@d)); fw=nz(np.cross(s,U))*-1 if np.cross(s,U)@F<0 else nz(np.cross(s,U)); p=np.arctan2(d@fw,d@U); q=p*HUNCH; A[b]=frame(np.cos(q)*U+np.sin(q)*F,L)@frame(d,s).T
        if talk: print(b,'lean',round(np.degrees(p)),'->',round(np.degrees(q)))
    d=nz(X[at['Head']]-X[at['Neck']]); s=W[at['Neck']][:,0]; s=s if s@sh>0 else -s; p=np.arctan2(d@F,d@U); q=p*NECK; A['Neck']=frame(np.cos(q)*U+np.sin(q)*F,L)@frame(d,s).T
    d=nz(X[at['HeadTop_End']]-X[at['Head']]); A['Head']=frame(np.cos(np.radians(-5))*F+np.sin(np.radians(-5))*U,L)@frame(FACE,EYES).T   # not the way of the bone: the way of the eyes
    if talk: print('neck',round(np.degrees(p)),'->',round(np.degrees(q)),'head bone',d.round(2))
    for S,sd in(('Left',1),('Right',-1)):
        a,b,c,e=[X[at[S+k]] for k in('Arm','ForeArm','Hand','Shoulder')]; d1,d2=nz(b-a),nz(c-b); h=nz(np.cross(d1,d2)); dT=L*sd; hT=nz(np.cross(dT,F)); A[S+'Arm']=frame(dT,hT)@frame(d1,h).T; A[S+'ForeArm']=frame(dT,hT)@frame(d2,h).T
        B=A['Spine2']; dt=B@nz(a-e); A[S+'Shoulder']=arc(dt,nz(dT+U*.10))@B
        w=T[:,at[S+'Hand']]>.6; P=g['V'][w]; ax=nz(P.mean(0)-c); A[S+'Hand']=A[S+'ForeArm']
        if talk: print(S,'elbow',round(np.degrees(np.arccos(d1@d2))),'glove against forearm',round(np.degrees(np.arccos(ax@d2))),'centre',round(float(np.linalg.norm(P.mean(0)-c)),3),'far',round(float(((P-c)@ax).max()),3),'back',round(float(((P-c)@ax).min()),3),'wide',np.round(np.ptp((P-c)-((P-c)@ax)[:,None]*ax,axis=0),3))
        for k in n:
            if k.startswith(S+'Hand') and k!=S+'Hand': A[k]=A[S+'Hand']
        a,b,c,t=[X[at[S+k]] for k in('UpLeg','Leg','Foot','ToeBase')]; d1,d2=nz(b-a),nz(c-b); h=nz(np.cross(d1,d2)); 
        if talk: print(S,'knee',round(np.degrees(np.arccos(d1@d2))),'hinge',h.round(2),'to his left',round(float(h@L),2))
        A[S+'UpLeg']=frame(-U,L)@frame(d1,h).T; A[S+'Leg']=frame(-U,L)@frame(d2,h).T
        f=t-c; y=np.arctan2(-f[2],f[0]); ca,sa=np.cos(-y),np.sin(-y); Y=np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]]); A[S+'Foot']=Y; A[S+'ToeBase']=Y; w=(T[:,at[S+'Foot']]+T[:,at[S+'ToeBase']]+T[:,at.get(S+'Toe_End',0)])>.5; P=(g['V'][w]-c)@Y.T
        if talk: k=P[:,0]; lo=[round(float(P[(k>=u)&(k<v),1].min()+c[1]),3) for u,v in zip(np.linspace(k.min(),k.max(),6)[:-1],np.linspace(k.min(),k.max(),6)[1:]+1e-6)]; print(S,'foot heading',round(np.degrees(y)),'heading after',(Y@f).round(3),'sole from heel to toe',lo,'long',round(float(np.ptp(k)),3))
    N=np.zeros((len(n),3,3)); par=g['parent']; Y=np.zeros((len(n),3))
    for i,k in enumerate(n): B=k; 
    for i,k in enumerate(n):
        p=par[i]; N[i]=(A[k] if k in A else N[p]@W[p].T)@W[i] if k in A or p>=0 else W[i]
        if k not in A: A[k]=N[p]@W[p].T
        Y[i]=X[i] if p<0 else Y[p]+N[p]@W[p].T@(X[i]-X[p])
    low=np.mean([Y[at[s+'Foot'],1]-X[at[s+'Foot'],1] for s in('Left','Right')]); Y[:,1]-=low; Y[:,[0,2]]-=Y[at['Hips'],[0,2]]; return N,Y,A
def skin(g,N,Y):
    X,W=g['world'][:,:3,3],g['world'][:,:3,:3]; T=weights(g); V=np.zeros_like(g['V']); M=np.zeros_like(V)
    for i in range(len(N)):
        k=T[:,i]>0
        if k.any(): Q=N[i]@W[i].T; V[k]+=T[k,i:i+1]*((g['V'][k]-X[i])@Q.T+Y[i]); M[k]+=T[k,i:i+1]*(g['N'][k]@Q.T)
    return V,nz(M)
if __name__=='__main__':
    import view,cv2; g=glb.read('glb/boxer_rig.glb'); N,Y,A=stand(g,True); V,M=skin(g,N,Y); n=g['names']; at={k:i for i,k in enumerate(n)}; print('height',V[:,1].max().round(3),'lowest',V[:,1].min().round(3),'head',Y[at['Head']].round(3),'hips',Y[at['Hips']].round(3)); np.savez('/tmp/ubN.npz',N=N,Y=Y)
    col=cv2.resize(g['im']['col'],(2048,2048),interpolation=cv2.INTER_AREA); L=view.Look(V,g['I'],M,g['U'],col); c=(V.min(0)+V.max(0))/2; h=np.ptp(V[:,1]); S=[]
    for d in((1,0,0),(.7,.1,-.7),(0,0,1),(-1,0.1,.2)): S.append(L.shot(c+np.array(d)*h*2.3,c,fov=30,w=460,h=560,ao=5))
    cv2.imwrite('/tmp/ub.jpg',view.sheet(S,4),[1,88])
