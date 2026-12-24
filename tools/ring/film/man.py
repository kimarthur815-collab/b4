# people for the old films: a MakeHuman body in any shape, dressed, on bones that take recorded movement. x ahead, y up, z to the right, metres
import sys,json,numpy as np,gzip,struct,os,functools
sys.path.insert(0,'/home/claude/b4-no-exit/tools/me'); from mh import body,pack,dress,A,H
sys.path.insert(1,'/home/claude/box/move'); import bvh as BV
TG=A+'web/targets/'; TX=A+'textures/'
def arrays(f):
    b=gzip.decompress(open(f,'rb').read()); L=struct.unpack('<I',b[4:8])[0]; j=json.loads(b[8:8+L]); o0=8+L; o0+=(-o0)%4; ty={'Uint32Array':'<u4','Float32Array':'<f4','Uint16Array':'<u2','Uint8Array':'u1','Int16Array':'<i2','Int32Array':'<i4','Int8Array':'i1'}
    return j['meta'],{a['name']:np.frombuffer(b,ty[a['type']],a['length'],o0+a['offset']) for a in j['arrays']}
@functools.lru_cache(None)
def target(n):
    if n.startswith('own/'): # straight out of MakeHuman itself (CC0): index x y z
        r=np.array([[float(v) for v in l.split()] for l in open('/home/claude/film/src/baby/'+n[4:]+'.target') if l.strip() and l[0]!='#']); return r[:,0].astype(int),r[:,1:]
    f=TG+('expression-units' if n.startswith('expression') else n.replace('/','_'))+'.pack'; m,r=arrays(f); o,c,k=m['targets'][n]; q=slice(o,o+c); sum_=lambda a,t: np.cumsum(a[q].astype(np.int64)).astype(t)
    return sum_(r['idx'],np.uint16).astype(int), np.stack([sum_((r[a+'lo'].astype(np.uint16)|(r[a+'hi'].astype(np.uint16)<<8)).view(np.int16),np.int16) for a in 'xyz'],-1)*k
V0,T0,G0=body(); SK=json.load(open(H+'default.mhskel')); WT=json.load(open(H+'weights.mhw'))['weights']
u=lambda a:np.asarray(a,float)/max(np.linalg.norm(a),1e-12)
def arc(a,b):
    a,b=u(a),u(b); v=np.cross(a,b); c=a@b
    if c<-.9999: p=u(np.cross(a,[1,0,0] if abs(a[0])<.9 else [0,1,0])); return 2*np.outer(p,p)-np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def about(ax,a): ax=u(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
# which of our bones a MakeHuman bone goes with, and how far
def owner(b):
    n,s=(b.split('.')+[''])[:2]; S={'L':'Left','R':'Right','':''}[s]
    for k,v in (('upperarm01','Arm'),('upperarm02','Arm'),('lowerarm01','ForeArm'),('lowerarm02','ForeArm2'),('wrist','Hand'),('metacarpal','Hand'),('finger1','Thumb'),('finger','Fingers'),('clavicle','Shoulder'),('shoulder01','Shoulder'),('upperleg','UpLeg'),('lowerleg','Leg'),('foot','Foot'),('toe','ToeBase')):
        if n.startswith(k): 
            if v=='Fingers' : return S+'F'+n.split('-')[1]
            if v=='Thumb': return S+'T'+n.split('-')[1]
            return S+v
    if n in('root','pelvis') : return 'Hips'
    if n in('spine05','spine04'): return 'Spine'
    if n=='spine03': return 'Spine1'
    if n in('spine02','spine01','breast'): return 'Spine2'
    if n.startswith('neck'): return 'Neck'
    return 'Head'
BONES=['Hips','Spine','Spine1','Spine2','Neck','Head']+[s+b for s in('Left','Right') for b in('Shoulder','Arm','ForeArm','ForeArm2','Hand','F1','F2','F3','T1','T2','T3','UpLeg','Leg','Foot','ToeBase')]; AT={b:i for i,b in enumerate(BONES)}
UP={'Spine':'Hips','Spine1':'Spine','Spine2':'Spine1','Neck':'Spine2','Head':'Neck'}
for s in('Left','Right'): UP.update({s+'Shoulder':'Spine2',s+'Arm':s+'Shoulder',s+'ForeArm':s+'Arm',s+'ForeArm2':s+'ForeArm',s+'Hand':s+'ForeArm2',s+'F1':s+'Hand',s+'F2':s+'F1',s+'F3':s+'F2',s+'T1':s+'Hand',s+'T2':s+'T1',s+'T3':s+'T2',s+'UpLeg':'Hips',s+'Leg':s+'UpLeg',s+'Foot':s+'Leg',s+'ToeBase':s+'Foot'})
PAR=[AT[UP[b]] if b in UP else -1 for b in BONES]
KID={'Hips':'Spine','Spine':'Spine1','Spine1':'Spine2','Spine2':'Neck','Neck':'Head'}
for s in('Left','Right'): KID.update({s+'Shoulder':s+'Arm',s+'Arm':s+'ForeArm',s+'ForeArm':s+'Hand',s+'ForeArm2':s+'Hand',s+'UpLeg':s+'Leg',s+'Leg':s+'Foot',s+'Foot':s+'ToeBase'})
HEADS={'Hips':'root','Spine':'spine05','Spine1':'spine03','Spine2':'spine02','Neck':'neck01','Head':'head'}
for s,q in(('Left','L'),('Right','R')): HEADS.update({s+'Shoulder':'clavicle.'+q,s+'Arm':'upperarm01.'+q,s+'ForeArm':'lowerarm01.'+q,s+'ForeArm2':'lowerarm02.'+q,s+'Hand':'wrist.'+q,s+'F1':'finger3-1.'+q,s+'F2':'finger3-2.'+q,s+'F3':'finger3-3.'+q,s+'T1':'finger1-1.'+q,s+'T2':'finger1-2.'+q,s+'T3':'finger1-3.'+q,s+'UpLeg':'upperleg01.'+q,s+'Leg':'lowerleg01.'+q,s+'Foot':'foot.'+q,s+'ToeBase':'toe2-1.'+q})
class Man:
    """tall: metres. shape: {morph: weight}. wear: names of packed clothes, hair, shoes"""
    def __init__(s,tall=1.72,shape={},wear=(),skin='young_asian_male',limbs=None):
        V=V0.copy()
        for n,k in shape.items(): i,d=target(n); np.add.at(V,i,d*k)
        if limbs: V=limbs(V)
        b=np.unique(G0['body'][0]); lo=V[b,1].min(); K=tall/(V[b,1].max()-lo); s.game=lambda P:np.c_[P[:,2],P[:,1]-lo,-P[:,0]]*K; s.K=K; s.raw=V; s.V=s.game(V)
        J={n:s.V[i].mean(0) for n,i in SK['joints'].items()}; s.X0=np.array([J[HEADS[n]+'____head'] for n in BONES]); s.tips={q:J['finger3-3.'+k+'____tail'] for q,k in(('Left','L'),('Right','R'))}
        W=np.zeros((len(V),len(BONES)),np.float32)
        for n,L in WT.items():
            a=np.array(L,float); 
            if len(a): np.add.at(W[:,AT[owner(n)]],a[:,0].astype(int),a[:,1])
        W/=np.maximum(W.sum(1,keepdims=True),1e-9); s.W=W; s.parts={}; s.add('body',*G0['body']); s.skin=skin
        for n in wear: s.put_on(n)
    def add(s,name,F,FT,V=None,W=None,T=None,tex=None,meta=None):
        F=np.asarray(F); s.parts[name]=dict(F=F,FT=np.asarray(FT),V=s.V if V is None else V,W=s.W if W is None else W,T=T0 if T is None else T,tex=tex,meta=meta or {}); return s.parts[name]
    def put_on(s,n):
        P,m,r=dress(s.raw,n); R=r['refs'].reshape(-1,3); w=r['weights'].reshape(-1,3); W=np.einsum('nk,nkb->nb',np.clip(w,0,1),s.W[R]); W/=np.maximum(W.sum(1,keepdims=True),1e-9); fs=r['faceSizes']; o=np.r_[0,np.cumsum(fs)]; fv=r['faceVerts'].astype(int); 
        fu=r['faceUVs'].astype(int) if 'faceUVs' in r else fv; T=r['uvs'].reshape(-1,2) if 'uvs' in r else r[[k for k in r if 'uv' in k.lower()][0]].reshape(-1,2)
        F=[fv[o[i]:o[i+1]] for i in range(len(fs))]; U=[fu[o[i]:o[i+1]] for i in range(len(fs))]; F=np.array([list(f)+[f[-1]]*(4-len(f)) for f in F]); U=np.array([list(f)+[f[-1]]*(4-len(f)) for f in U]); s.add(n,F,U,s.game(P),W,T,m['material'].get('diffuse'),m); s.parts[n]['hide']=r.get('deleteVerts'); return s
    # ---- where every bone is, from how it is turned in the room
    def fk(s,R,h):
        X=np.zeros_like(s.X0); X[0]=h
        for i,p in enumerate(PAR):
            if p>=0: X[i]=X[p]+R[p]@(s.X0[i]-s.X0[p])
        return X
    def skin_(s,R,X,name='body'):
        q=s.parts[name]; V=q['V']; out=np.zeros_like(V)
        for i in range(len(BONES)):
            w=q['W'][:,i]; k=w>1e-5
            if k.any(): out[k]+=w[k,None]*((V[k]-s.X0[i])@R[i].T+X[i])
        return out
    def rest(s): return np.repeat(np.eye(3)[None],len(BONES),0),s.X0[0].copy()
    # a hand or a foot to a place: turns the two bones above it. pole: where the elbow points to
    def reach(s,R,h,S,T,pole,k=1.,leg=False):
        a,b,c=(S+'UpLeg',S+'Leg',S+'Foot') if leg else (S+'Arm',S+'ForeArm',S+'Hand'); X=s.fk(R,h); A_,B_,C_=X[AT[a]],X[AT[b]],X[AT[c]]; T=C_+(np.asarray(T)-C_)*k; l1=np.linalg.norm(B_-A_); l2=np.linalg.norm(C_-B_); v=T-A_; d=np.linalg.norm(v); n=v/max(d,1e-9); d=min(max(d,abs(l1-l2)*1.02),(l1+l2)*.999); p=np.asarray(pole)-A_; p=u(p-n*(p@n)); ca=(l1*l1+d*d-l2*l2)/(2*l1*d); E=A_+n*l1*ca+p*l1*np.sqrt(max(0,1-ca*ca)); T2=A_+n*d
        q=arc(B_-A_,E-A_); s.turn(R,a,q); q2=arc(q@(C_-B_),T2-E); s.turn(R,b,q2); return R
    # turns a bone and all that hangs on it
    def turn(s,R,b,q):
        i0=AT[b]; mine={i0}
        for i in range(i0+1,len(BONES)):
            if PAR[i] in mine: mine.add(i)
        for i in mine: R[i]=q@R[i]
        return R
# ---- recorded movement
C=np.array([[0,0,1],[0,1,0],[-1,0,0.]]); SRC={'Hips':'Hips','Spine':'LowerBack','Spine1':'Spine','Spine2':'Spine1','Neck':'Neck','Head':'Head'}
for s in('Left','Right'):
    for b in('Shoulder','Arm','ForeArm','Hand','UpLeg','Leg','Foot','ToeBase'): SRC[s+b]=s+b
    SRC[s+'ForeArm2']=s+'ForeArm'
@functools.lru_cache(None)
def take(n):
    N,P,O,Ch,D,dt=BV.load('/home/claude/film/bvh/'+n+'.bvh'); R,X=BV.fk(N,P,O,Ch,D[1:]); return {b:i for i,b in enumerate(N)},R,X,O,dt
class Move:
    """a piece of recorded movement on a man. head: the way he goes is turned to +x"""
    def __init__(s,man,n,a=0,b=None,turn=None,mirror=False):
        ix,R,X,O,dt=take(n); s.dt=dt; s.man=man; R=R[a:b]; X=X[a:b]; s.n=len(R); Rs=np.einsum('ij,fbjk,lk->fbil',C,R,C); Xs=X@C.T; Ox=O@C.T
        if turn is None: d=Xs[-1,ix['Hips']]-Xs[0,ix['Hips']]; turn=np.arctan2(d[2],d[0]) if np.hypot(d[0],d[2])>3 else 0.
        c,q=np.cos(turn),np.sin(turn); Y=np.array([[c,0,q],[0,1,0],[-q,0,c]]); Rs=Y@Rs; Xs=Xs@Y.T; s.R=np.zeros((s.n,len(BONES),3,3)); 
        for i,bn in enumerate(BONES):
            if bn in SRC:
                Al=np.eye(3); kid=KID.get(bn)
                if kid and kid in SRC and bn not in('Hips','Spine','Spine1','Spine2','Neck','LeftShoulder','RightShoulder'): Al=arc(man.X0[AT[kid]]-man.X0[i] if not bn.endswith('ForeArm2') else man.X0[AT[kid]]-man.X0[AT[bn[:-1]]],Ox[ix[SRC[kid]]] if not bn.endswith('ForeArm2') else Ox[ix[SRC[kid]]])
                elif bn.endswith('Hand'): Al=arc(man.X0[AT[bn[:-4]+'F1']]-man.X0[i],Ox[ix[SRC[bn]]])
                s.R[:,i]=Rs[:,ix[SRC[bn]]]@Al
            else: s.R[:,i]=s.R[:,PAR[i]]
        leg=lambda X_,g:np.linalg.norm(X_[g('LeftUpLeg')]-X_[g('LeftLeg')])+np.linalg.norm(X_[g('LeftLeg')]-X_[g('LeftFoot')]); k=leg(man.X0,lambda b:AT[b])/leg(Xs[0],lambda b:ix[b]); s.h=Xs[:,ix['Hips']]*k; s.h[:,[0,2]]-=s.h[0,[0,2]]
        # the soles on the floor
        low=[]; 
        for f in range(0,s.n,max(1,s.n//24)): x=man.fk(s.R[f],s.h[f]); low.append(min(x[AT['LeftToeBase'],1]-man.X0[AT['LeftToeBase'],1],x[AT['RightToeBase'],1]-man.X0[AT['RightToeBase'],1],x[AT['LeftFoot'],1]-man.X0[AT['LeftFoot'],1],x[AT['RightFoot'],1]-man.X0[AT['RightFoot'],1]))
        s.h[:,1]-=np.percentile(low,10)
    def at(s,t):
        f=min(max(t/s.dt,0),s.n-1.001); i=int(f); k=f-i; R=s.R[i]*(1-k)+s.R[i+1]*k; U,_,Vt=np.linalg.svd(R); return U@Vt,s.h[i]*(1-k)+s.h[i+1]*k
