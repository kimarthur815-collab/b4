# the shouting hands. body, bones and skin: MakeHuman (CC0). posed here, given sleeves here
import json,numpy as np,sys,base64,cv2
from PIL import Image
H='/home/claude/work/hand/'
norm=lambda a: a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def rot(axis,deg): # right-handed
    a=np.radians(deg); x,y,z=axis/np.linalg.norm(axis); c,s=np.cos(a),np.sin(a); C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def load():
    V=[];T=[];F=[];FT=[];g=''
    for l in open(H+'base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': T.append([float(x) for x in p[1:3]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f' and g=='body':
            q=[x.split('/') for x in p[1:]]; 
            if len(q)==3: q.append(q[2])
            F.append([int(x[0])-1 for x in q]); FT.append([int(x[1])-1 for x in q])
    V=np.array(V); T=np.array(T); F=np.array(F); FT=np.array(FT)
    def add(n,k):
        for l in open(H+n+'.target'):
            if l[0]=='#': continue
            p=l.split()
            if len(p)==4: V[int(p[0])]+=k*np.array([float(x) for x in p[1:]])
    add('asian-male-young',1); add('universal-male-young-averagemuscle-averageweight',.45); add('universal-male-young-averagemuscle-minweight',.35); add('universal-male-young-maxmuscle-averageweight',.20)
    return V/10,T,F,FT # metres
SK=json.load(open(H+'default.mhskel')); WT=json.load(open(H+'weights.mhw'))['weights']
S='.L'
CHAIN=['lowerarm01','lowerarm02','wrist']+[f'metacarpal{k}' for k in range(1,5)]+[f'finger{f}-{k}' for f in range(1,6) for k in range(1,4)]
CHAIN=[c+S for c in CHAIN]

def pose(V,J,P):
    """P: {bone: (flex, spread, twist) in degrees}. every bone turns about its own joint, in the axes of the finger it belongs to"""
    j=lambda n: J[n]; h=lambda b: j(b+'____head'); t=lambda b: j(b+'____tail')
    wr=h('wrist'+S); mid=h('finger3-1'+S); F=norm(mid-wr); side=norm(h('finger2-1'+S)-h('finger5-1'+S)) # towards the thumb
    N=norm(np.cross(F,side)) # out of the back or the palm: decide by where the fingers curl
    curl=t('finger3-3'+S)-mid; N=N if np.dot(curl,N)>0 else -N # N: out of the palm
    ax={}
    for f in range(1,6):
        a,b,c=h(f'finger{f}-1'+S),t(f'finger{f}-1'+S),t(f'finger{f}-3'+S); n=np.cross(b-a,c-b); d=norm(c-a)
        if f>1: n=np.cross(d,N) # turns the finger towards the palm
        n=norm(n); ax[f]=(n if f>1 else n, N, d)
    G={}
    def glob(b):
        if b in G: return G[b]
        q=SK['bones'][b]; p=q['parent']; M=glob(p) if p in CHAIN else (np.eye(3),np.zeros(3)); R=np.eye(3)
        k=b[:-2]
        if k in P:
            fl,sp,tw=P[k]
            if k.startswith('finger'): a=ax[int(k[6])]
            elif k.startswith('metacarpal'): a=(norm(np.cross(F,N)),N,F)
            else: a=(norm(np.cross(F,N)),N,norm(wr-h('lowerarm01'+S)))
            R=rot(a[2],tw)@rot(a[1],sp)@rot(a[0],fl)
        o=h(b); Rg=M[0]@R; tg=M[0]@(o-R@o)+M[1]; G[b]=(Rg,tg); return G[b]
    W=np.zeros((len(V),len(CHAIN))); 
    for i,b in enumerate(CHAIN):
        for v,w in WT.get(b,[]): W[v,i]+=w
    for b in ('upperarm01','upperarm02','shoulder01'):
        for v,w in WT.get(b+S,[]): W[v,0]+=w
    s=W.sum(1,keepdims=True); W=np.where(s>0,W/np.maximum(s,1e-9),0); O=np.zeros_like(V)
    for i,b in enumerate(CHAIN): R,tr=glob(b); O+=W[:,i:i+1]*(V@R.T+tr)
    O=np.where(s>0,O,V); Jp={}
    for b in CHAIN: R,tr=glob(b); Jp[b+'h']=R@h(b)+tr; Jp[b+'t']=R@t(b)+tr
    return O,Jp,(F,side,N),W

def subdivide(V,F,U,FU):
    """Catmull-Clark; the texture places are only halved"""
    n=len(V); fp=V[F].mean(1); fu=U[FU].mean(1); E={}; Ef=[]; ev=[]
    fe=np.zeros_like(F)
    for i,f in enumerate(F):
        for k in range(4):
            a,b=int(f[k]),int(f[(k+1)%4]); key=(min(a,b),max(a,b))
            if key not in E: E[key]=len(ev); ev.append(key); Ef.append([])
            fe[i,k]=E[key]; Ef[E[key]].append(i)
    ev=np.array(ev); em=V[ev].mean(1); ep=em.copy(); bd=np.array([len(x)<2 for x in Ef])
    for i,x in enumerate(Ef):
        if len(x)>1: ep[i]=(V[ev[i]].sum(0)+fp[x[0]]+fp[x[1]])/4
    cnt=np.zeros(n); fs=np.zeros((n,3)); 
    for i,f in enumerate(F):
        for v in f: cnt[v]+=1; fs[v]+=fp[i]
    en=np.zeros(n); es=np.zeros((n,3)); bn=np.zeros(n); bs=np.zeros((n,3))
    for i,(a,b) in enumerate(ev):
        for v in (a,b):
            en[v]+=1; es[v]+=em[i]
            if bd[i]: bn[v]+=1; bs[v]+=em[i]
    k=np.maximum(cnt,1)[:,None]; NV=(fs/k+2*es/np.maximum(en,1)[:,None]+(k-3)*V)/k; NV=np.where((bn>1)[:,None],V*.5+bs/np.maximum(bn,1)[:,None]*.5,NV); NV=np.where((cnt==0)[:,None],V,NV)
    P=np.vstack([NV,ep,fp]); o1=n; o2=n+len(ep); NF=[];NFU=[]; UU=[U]; uo=len(U); EU={}
    un=[]; 
    def eu(a,b):
        key=(min(a,b),max(a,b))
        if key not in EU: EU[key]=uo+len(un); un.append((U[a]+U[b])/2)
        return EU[key]
    fuo=[]; 
    for i,f in enumerate(F):
        u=FU[i]; c=[eu(int(u[k]),int(u[(k+1)%4])) for k in range(4)]; fuo.append(c)
    base=uo+len(un)
    for i,f in enumerate(F):
        for q in range(4):
            NF.append([f[q],o1+fe[i,q],o2+i,o1+fe[i,(q+3)%4]]); NFU.append([FU[i][q],fuo[i][q],base+i,fuo[i][(q+3)%4]])
    return P,np.array(NF),np.vstack([U,np.array(un),fu]),np.array(NFU)

def normals(V,F):
    n=np.zeros_like(V); a=V[F[:,2]]-V[F[:,0]]; b=V[F[:,3]]-V[F[:,1]]; c=np.cross(a,b)
    for k in range(4): np.add.at(n,F[:,k],c)
    return norm(n)
