# lays the cloth around the newborn and keeps what came out: src/baby/wrap.npz. her own space: x in front of her, y to her head, z to her right
from baby import *
from scipy.ndimage import gaussian_filter1d as gf, gaussian_filter as g2
def lying(m,hand=0.,look=.0,at=None,palm=0.):
    """drawn-up legs, one arm folded under the cloth, the left hand out at the chin. hand: 0 at the chin .. 1 stretched out"""
    R,h=m.rest(); X0=m.X0
    for S,q in(('Left',-1),('Right',1)):
        m.turn(R,S+'UpLeg',about([0,0,1],1.45)); m.turn(R,S+'UpLeg',about([0,1,0],-q*.08)); m.turn(R,S+'Leg',about([0,0,1],-2.05)); m.turn(R,S+'Foot',about([0,0,1],.2))
    X=m.fk(R,h); sh=X[AT['RightArm']]; m.reach(R,h,'Right',(.075,sh[1]-.085,-.005),(.06,sh[1]-.14,.13)); 
    sl=X[AT['LeftArm']]; p=np.array([.078,sl[1]+.004,-.050])*(1-hand)+(np.array([.130,sl[1]-.034,-.078]) if at is None else np.asarray(at))*hand; m.reach(R,h,'Left',p,(.045,sl[1]-.13,-.115)); 
    if palm: X=m.fk(R,h); m.turn(R,'LeftForeArm2',about(X[AT['LeftHand']]-X[AT['LeftForeArm']],palm*.5)); m.turn(R,'LeftHand',about(X[AT['LeftHand']]-X[AT['LeftForeArm']],palm*.5))
    # the hand lies open a little, the fingers bent as a newborn's are
    fore=u(m.fk(R,h)[AT['LeftHand']]-m.fk(R,h)[AT['LeftForeArm']]); 
    for S,q,c in(('Left',-1,.42),('Right',1,1.1)):
        X=m.fk(R,h); y=u(X[AT[S+'F1']]-X[AT[S+'Hand']]); t=u(X[AT[S+'T1']]-X[AT[S+'F1']]); t=u(t-y*(t@y)); n=np.cross(y,t)*q  # bends about the axis towards the thumb
        for b,k in(('F1',.8),('F2',1.2),('F3',.9)): m.turn(R,S+b,about(t,q*c*k*(1 if S=='Left' else 1)))
    m.turn(R,'Neck',about([0,0,1],-.10)); m.turn(R,'Head',about([0,1,0],-look)); return R,h
def sections(P,ys,A=96,w=.016):
    a=np.arange(A)/A*2*np.pi; D=np.stack([np.cos(a),np.sin(a)],1); H_=[]; C_=[]
    for y in ys:
        q=P[np.abs(P[:,1]-y)<w][:,[0,2]]
        if len(q)<4: H_.append(None); C_.append(None); continue
        c=(q.max(0)+q.min(0))/2; h=((q-c)@D.T).max(0); H_.append(h); C_.append(c)
    ok=[i for i,h in enumerate(H_) if h is not None]; 
    for i in range(len(ys)):
        if H_[i] is None: j=min(ok,key=lambda k:abs(k-i)); H_[i]=H_[j]*.6; C_[i]=C_[j]
    return a,np.array(H_),np.array(C_)
def rad(h,a):
    d=np.cos(a[:,None]-a[None]); d=np.where(d>.05,h[None]/np.maximum(d,.05),9); return d.min(1)
import ctypes as CT
LB=CT.CDLL('/home/claude/film/pbd.so'); PF=lambda a:a.ctypes.data_as(CT.c_void_p); HOLD=[]
def distances(P,N,h=.003,pad=.05):
    """how far every place of a grid is from these points, negative inside"""
    from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter as g3
    lo=P.min(0)-pad; n=np.ceil((P.max(0)+pad-lo)/h).astype(int)+1; G=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*h for i in range(3)],indexing='ij'),-1).reshape(-1,3); t=cKDTree(P); d,i=t.query(G,k=4,workers=2); w=1/(d+1e-4)**2; w/=w.sum(1,keepdims=True); s=(((G[:,None]-P[i])*N[i]).sum(-1)*w).sum(1); near=d[:,0]<.010; D=np.where(near,s,np.sign(s)*d[:,0]); D=g3(D.reshape(n),.7).astype(np.float32); HOLD.append(D); lo=lo.astype(np.float32); HOLD.append(lo); LB.field(PF(D),*[int(v) for v in n],PF(lo),CT.c_float(h)); return D,lo
def nbrs(F,n):
    """pairs along the edges, and pairs across them for the stiffness"""
    E=set(); D=set(); 
    for f in F:
        f=list(dict.fromkeys(f)); k=len(f)
        for i in range(k): E.add((min(f[i],f[i-1]),max(f[i],f[i-1])))
        if k==4: D.add((min(f[0],f[2]),max(f[0],f[2]))); D.add((min(f[1],f[3]),max(f[1],f[3])))
    A=[set() for _ in range(n)]; [ (A[a].add(b),A[b].add(a)) for a,b in E]; return np.array(sorted(E)),np.array(sorted(D)),A
def cloth(V,F,held=None,to=None,grow=(1.05,1.03),axis=None,steps=260,it=14,suck=14.,g=(-7,0,0),thick=.0035,bend=.16,seed=1,fric=.35,noise=.0012):
    """grow: how much more cloth there is than it needs, along her and around her"""
    n=len(V); E,D,A=nbrs(F,n); V=np.asarray(V,float); rng=np.random.default_rng(seed); l=lambda P:np.linalg.norm(V[P[:,0]]-V[P[:,1]],axis=1); dy=np.abs(V[E[:,0],1]-V[E[:,1],1])/np.maximum(l(E),1e-9); LE=l(E)*(grow[1]+(grow[0]-grow[1])*dy**2); dd=np.abs(V[D[:,0],1]-V[D[:,1],1])/np.maximum(l(D),1e-9); LD=l(D)*(grow[1]+(grow[0]-grow[1])*dd**2)
    B=[]; 
    for i in range(n): # over two edges, straight on
        for a in A[i]:
            for b in A[i]:
                if a<b:
                    p=V[a]-V[i]; q=V[b]-V[i]
                    if p@q<-.75*np.linalg.norm(p)*np.linalg.norm(q): B.append((a,b))
    B=np.array(B); LB_=l(B)*1.03; P_=np.concatenate([E,D,B]); L=np.concatenate([LE,LD,LB_]).astype(np.float32); K=np.r_[np.full(len(E),1.),np.full(len(D),.35),np.full(len(B),bend)].astype(np.float32); C=np.r_[np.full(len(E),.75),np.full(len(D),.12),np.full(len(B),bend)].astype(np.float32); o=rng.permutation(len(P_)); P_=P_[o].astype(np.int32).copy(); L=L[o].copy(); K=K[o].copy(); C=C[o].copy()
    x=(V+rng.normal(0,noise,V.shape)).astype(np.float32).copy(); w=np.ones(n,np.float32) if held is None else (1-np.asarray(held)).astype(np.float32); tg=(V if to is None else to).astype(np.float32).copy(); gv=np.array(g,np.float32); x[w==0]=V[w==0]
    LB.run(PF(x),PF(w),n,PF(P_),PF(L),PF(K),PF(C),len(P_),steps,it,CT.c_float(1/90),PF(gv),CT.c_float(suck),CT.c_float(thick),CT.c_float(fric),CT.c_float(.94),PF(tg),0,None,CT.c_float(0)); return x.astype(float)
def outward(V,F): 
    Q=np.array([list(f)+[f[-1]]*(4-len(f)) for f in F]); n=np.zeros_like(V); f=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]); [np.add.at(n,Q[:,i],f) for i in range(4)]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
if __name__=='__main__':
    m=newborn(); R,h=lying(m); X=m.fk(R,h); P=m.skin_(R,X); b=np.unique(G0['body'][0]); arm=m.W[:,[AT['LeftForeArm2'],AT['LeftHand']]+[AT['Left'+f] for f in('F1','F2','F3','T1','T2','T3')]].sum(1)>.3; B=P[[v for v in b if not arm[v]]]
    top=B[:,1].max(); low=B[:,1].min(); chin=X[AT['Head']][1]; sh=X[AT['LeftArm']][1]; print('low',low,'top',top,'neck',chin,'shoulder',sh); NB=outward(P,G0['body'][0]); far=np.array([v for v in b if not arm[v] and P[v,1]>sh+.03]); t=time.time()
    # what is under the cloth is a round bundle, not a body: other cloths, wadding
    A=112; ys=np.linspace(low-.030,top+.030,92); a,H_,C_=sections(B,ys,A,.030); H_=g2(H_,(3.5,2.2),mode=('nearest','wrap')); C_=gf(C_,4,axis=0); r=np.array([rad(h_,a) for h_ in H_]); r=g2(r,(2.5,2.),mode=('nearest','wrap')); e=np.clip((ys-ys[0])/.085,0,1); r=(r+.007)*np.sqrt(np.clip(1-(1-e)**2,0,1))[:,None]
    put=lambda r,ys=ys: np.stack([C_[:,None,0]+r*np.cos(a),np.repeat(ys[:,None],A,1),C_[:,None,1]+r*np.sin(a)],-1).reshape(-1,3); grid=lambda n,A=A:[(j*A+i,j*A+(i+1)%A,(j+1)*A+(i+1)%A,(j+1)*A+i) for j in range(n-1) for i in range(A)]
    Q=put(r); FQ=grid(len(ys)); NQ=outward(Q,FQ); NQ*=np.sign((NQ*(Q-np.c_[np.repeat(C_[:,0],A),Q[:,1],np.repeat(C_[:,1],A)])).sum()); k=Q[:,1]<sh+.012; SP=np.concatenate([P[far],Q[k]]); SN=np.concatenate([NB[far],NQ[k]]); distances(SP,SN); print('field',round(time.time()-t,1))
    # first layer: a sack with a hood
    r1=r+.008; e2=np.clip((ys[-1]-ys)/.060,0,1); r1=r1*(.10+.90*np.sqrt(np.clip(1-(1-e2)**2,0,1)))[:,None]; r1=np.where((ys>chin-.01)[:,None],r1+.006,r1); V=put(r1)
    yy=np.repeat(ys,A); aa=np.tile((a+np.pi)%(2*np.pi)-np.pi,len(ys)); cy=chin+.050; oy=(yy-cy)/np.where(yy>cy,.062,.092); oa=(aa+.22*np.clip((cy-yy)/.08,0,1))/1.02; val=oy**2+oa**2; hole=val<1
    F=[f for f in grid(len(ys)) if not all(hole[v] for v in f)]; used=np.unique(np.array(F)); ma=-np.ones(len(V),int); ma[used]=np.arange(len(used)); F=[tuple(ma[v] for v in f) for f in F]; 
    e_=set(); cnt={}
    for f in F:
        for x_,y_ in zip(f,f[1:]+f[:1]): k_=(min(x_,y_),max(x_,y_)); cnt[k_]=cnt.get(k_,0)+1
    rim=np.array(sorted({v for k_,c_ in cnt.items() if c_==1 for v in k_ if ys[0]+.05<yy[used][v]<ys[-1]-.004})); uy=yy[used].copy(); ua=aa[used].copy(); 
    for v in rim: # straight out from the middle of the face until the curve is met
        s_=1/np.sqrt(val[used][v]); y2=cy+(uy[v]-cy)*s_; oa2=((ua[v]+.22*np.clip((cy-uy[v])/.08,0,1))/1.02)*s_; a2=oa2*1.02-.22*np.clip((cy-y2)/.08,0,1); uy[v]=y2; ua[v]=a2
    from scipy.ndimage import map_coordinates as mc
    fj=(uy-ys[0])/(ys[1]-ys[0]); fi=(ua%(2*np.pi))/(2*np.pi)*A; rr_=mc(np.pad(r1,((0,0),(0,1)),mode='wrap'),[fj,np.minimum(fi,A)],order=1,mode='nearest'); V=np.stack([np.interp(uy,ys,C_[:,0])+rr_*np.cos(ua),uy,np.interp(uy,ys,C_[:,1])+rr_*np.sin(ua)],-1); pin=(((np.cos(aa[used])<-.93)&(yy[used]>low+.05)&(yy[used]<sh))|((val[used]<1.10)&(yy[used]>chin+.02))).astype(float)
    t=time.time(); W1=cloth(V,F,pin,grow=(1.10,1.045),suck=9.,bend=.10,noise=.002); print('first layer',len(V),round(time.time()-t,1),'s moved',np.abs(W1-V).max())
    N1=outward(W1,F); N1*=np.sign(np.sum(N1*(W1-np.c_[np.full(len(W1),W1[:,0].mean()),W1[:,1],np.zeros(len(W1))]),1).mean())
    # second: a corner taken across the front and tucked in at the other side
    distances(np.concatenate([SP,W1]),np.concatenate([SN,N1])); r2=g2(r,(1.5,1.5),mode=('nearest','wrap'))+.018; U=np.linspace(-2.75,1.75,120); n2=len(U); n3=58; edge=sh+.006-.165*np.clip((U+1.7)/3.2,0,1)**1.1; lo_=low-.012; T_=np.linspace(0,1,n3); Y=lo_+T_[:,None]*(edge-lo_)[None]; q=np.repeat(U[None],n3,0); rr_=mc(np.pad(r2,((0,0),(0,1)),mode='wrap'),[(Y-ys[0])/(ys[1]-ys[0]),(q%(2*np.pi))/(2*np.pi)*A],order=1,mode='nearest'); V2=np.stack([np.interp(Y,ys,C_[:,0])+rr_*np.cos(q),Y,np.interp(Y,ys,C_[:,1])+rr_*np.sin(q)],-1).reshape(-1,3); F2=[(j*n2+i,j*n2+i+1,(j+1)*n2+i+1,(j+1)*n2+i) for j in range(n3-1) for i in range(n2-1)]; qq=q.ravel(); pin2=((qq<-2.55)|(qq>1.62)).astype(float); t=time.time(); to=V2.copy(); g=qq>1.62; to[g,1]+=(sh-.10-to[g,1])*.35; W2=cloth(V2,F2,pin2,to,grow=(1.06,1.0),suck=9.,seed=5,thick=.003,bend=.10,noise=.002); print('second layer',len(V2),round(time.time()-t,1),'s moved',np.abs(W2-V2).max())
    # soft folds, running the way the cloth was pulled
    rng=np.random.default_rng(12); N_=[g2(rng.normal(size=(64,64,64)),1.6,mode='wrap') for _ in range(2)]; N_=[n_/n_.std() for n_ in N_]
    def folds(W,F,amp,d,edge=None):
        n=outward(W,F); m_=np.c_[np.full(len(W),W[:,0].mean()),W[:,1],np.zeros(len(W))]; n*=np.sign((n*(W-m_)).sum()); an=np.arctan2(W[:,2],W[:,0]-W[:,0].mean()); al=an*.085; u1=W[:,1]*np.cos(d)+al*np.sin(d); v1=-W[:,1]*np.sin(d)+al*np.cos(d); f=0
        for k_,(wu,wv,am) in enumerate(((.0085,.055,1.),(.0045,.028,.45))): x_=mc(N_[k_],[u1/wu%64,v1/wv%64,np.full(len(W),7.+k_)],order=1,mode='grid-wrap'); f=f+am*(1-np.abs(np.tanh(x_*.9))*1.6)
        return W+n*(f*amp*np.clip((sh+.045-W[:,1])/.05,.25,1))[:,None]
    W1=folds(W1,F,.0016,.55); W2=folds(W2,F2,.0022,-.42)
    np.savez('/home/claude/film/src/baby/wrap.npz',V1=W1,F1=np.array(F),V2=W2,F2=np.array(F2))
