# the body in the pose it is dressed in: arms down, a torch in the right hand. in metres, x ahead, y up, z to the right
from see import *; import json,pickle
from scipy.spatial.transform import Rotation as Ro
import rig
SK=json.load(open(H+'default.mhskel')); WT=json.load(open(H+'weights.mhw'))['weights']
V,T,G=body()
for n,k in [('asian-male-young',1),('universal-male-young-averagemuscle-averageweight',.45),('universal-male-young-averagemuscle-minweight',.35),('universal-male-young-maxmuscle-averageweight',.20)]: V=morph(V,n,k)
RAW=V.copy(); foot=V[np.unique(G['body'][0]),1].min(); eye=V[np.unique(G['helper-l-eye'][0])].mean(0)
K=(1.62-.022)/((eye[1]-foot)); SOLE=.022
def game(P): return np.c_[P[:,2],P[:,1]-foot,-P[:,0]]*K+[0,SOLE,0]
def direc(P): return np.c_[P[:,2],P[:,1],-P[:,0]]
V=game(V); print('eye height',round((eye[1]-foot)*K+SOLE,3),'tall',V[np.unique(G['body'][0]),1].max().round(3))
J={n:V[i].mean(0) for n,i in SK['joints'].items()}
hd=lambda b: J[b+'____head']; tl=lambda b: J[b+'____tail']; par={b:q['parent'] for b,q in SK['bones'].items()}
u=lambda a: a/np.linalg.norm(a)
def arc(a,b):
    a,b=u(a),u(b); c=np.cross(a,b); s=np.linalg.norm(c); return Ro.identity() if s<1e-9 else Ro.from_rotvec(c/s*np.arctan2(s,a@b))
I=Ro.identity(); D={}
# where the limbs point, for the left (z<0) and the right side
def want(s): return dict(ua=u(np.array([-.02,-.965,.20*s])),la=u(np.array([.235,-.955,.075*s])),ha=u(np.array([.24,-.965,.02*s])),ul=u(np.array([.012,-1,.045*s])),ll=u(np.array([-.045,-1,.030*s])))
A={}
for S,s in (('L',-1),('R',1)):
    w=want(s); c='.'+S; ax=Ro.from_euler('x',4*s,degrees=True); 
    A['clavicle'+c]=A['shoulder01'+c]=ax; up=arc(ax.apply(hd('lowerarm01'+c)-hd('upperarm01'+c)),w['ua'])*ax; A['upperarm01'+c]=A['upperarm02'+c]=up
    lo=arc(up.apply(hd('wrist'+c)-hd('lowerarm01'+c)),w['la'])*up; A['lowerarm01'+c]=lo
    # the palm looks at the thigh
    mid=hd('finger3-1'+c)-hd('wrist'+c); ha=arc(lo.apply(mid),w['ha'])*lo; side=hd('finger2-1'+c)-hd('finger5-1'+c); f=w['ha']; q=ha.apply(side); q=u(q-f*(q@f)); goal=u(np.array([1.,0,.10*s])-f*(np.array([1.,0,.10*s])@f)); tw=np.arctan2(np.cross(q,goal)@f,q@goal); print(S,'hand turned by',round(np.degrees(tw),1)); ha=Ro.from_rotvec(f*tw)*ha; A['lowerarm02'+c]=Ro.from_rotvec(w['la']*tw*.55)*lo; A['wrist'+c]=ha
    for k in range(1,5): A[f'metacarpal{k}'+c]=ha
    # fingers: relaxed on the left, around a torch on the right
    N=u(np.cross(hd('finger2-1'+c)-hd('finger5-1'+c),hd('finger3-1'+c)-hd('wrist'+c))); tip=tl('finger3-3'+c)-hd('finger3-1'+c); N=N if N@tip>0 else -N
    FL={'L':{1:(8,14,12),2:(16,24,14),3:(22,30,18),4:(26,34,20),5:(28,34,20)},'R':{1:(30,38,42),2:(52,66,34),3:(58,72,40),4:(62,74,42),5:(62,70,42)}}[S]
    for fi in range(1,6):
        d=u(tl(f'finger{fi}-3'+c)-hd(f'finger{fi}-1'+c)); n=np.cross(d,N) if fi>1 else np.cross(hd('finger1-2'+c)-hd('finger1-1'+c),tl('finger1-3'+c)-hd('finger1-2'+c)); n=u(n); g=ha
        if fi==1 and S=='R': g=ha*Ro.from_rotvec(N*np.radians(6*s))*Ro.from_rotvec(u(hd('finger3-1'+c)-hd('wrist'+c))*np.radians(-34*s))
        for k in range(3): g=g*Ro.from_rotvec(n*np.radians(FL[fi][k])); A[f'finger{fi}-{k+1}'+c]=g
    ul=arc(hd('lowerleg01'+c)-hd('upperleg01'+c),w['ul']); A['upperleg01'+c]=A['upperleg02'+c]=ul; ll=arc(ul.apply(hd('foot'+c)-hd('lowerleg01'+c)),w['ll'])*ul; A['lowerleg01'+c]=A['lowerleg02'+c]=ll; fo=Ro.from_euler('y',-7*s,degrees=True); A['foot'+c]=fo
    for t in range(1,6):
        for k in range(1,4): A[f'toe{t}-{k}'+c]=fo
X={}; RT={}
def place_(b):
    if b in X: return
    p=par[b]
    if p: place_(p); RT[b]=A.get(b,RT[p] if not b.startswith(('toe','finger','meta')) else RT[p]); X[b]=X[p]+RT[p].apply(hd(b)-hd(p))
    else: RT[b]=A.get(b,I); X[b]=hd(b)
for b in par: place_(b)
def skin(P,W):
    """W: bones x weights for every point"""
    o=np.zeros_like(P)
    for b,w in W.items(): o+=w[:,None]*(RT[b].apply(P-hd(b))+X[b])
    return o
WB={b:np.zeros(len(V)) for b in WT}
for b,l in WT.items():
    if len(l): l=np.array(l); WB[b][l[:,0].astype(int)]=l[:,1]
s=sum(WB.values()); WB={b:w/np.maximum(s,1e-9) for b,w in WB.items() if w.any()}
VP=skin(V,WB); 
pos=lambda b,e='head': X[b]+(RT[b].apply(tl(b)-hd(b)) if e=='tail' else 0)
# ---------- his bones in this pose
gw,gx=rig.fk(rig.REST,rig.OFF[0]); at=rig.at; GA=[None]*len(rig.N); d=lambda a,b: gx[at[b]]-gx[at[a]]
for i,n in enumerate(rig.N):
    p=rig.P[i]; GA[i]=GA[p] if p>=0 else I
    for S,s in (('Left',-1),('Right',1)):
        w=want(s)
        if n==S+'Shoulder': GA[i]=I
        if n==S+'Arm': GA[i]=arc(d(S+'Arm',S+'ForeArm'),w['ua'])
        if n==S+'ForeArm': GA[i]=arc(GA[p].apply(d(S+'ForeArm',S+'Hand')),w['la'])*GA[p]
        if n==S+'Hand':
            g=arc(GA[p].apply(d(S+'Hand',S+'HandMiddle1')),w['ha'])*GA[p]; f=w['ha']; q=g.apply(gx[at[S+'HandIndex1']]-gx[at[S+'HandPinky1']]); q=u(q-f*(q@f)); goal=u(np.array([1.,0,.10*s])-f*(np.array([1.,0,.10*s])@f)); tw=np.arctan2(np.cross(q,goal)@f,q@goal); print('his',S,'hand turned by',round(np.degrees(tw),1)); GA[i]=Ro.from_rotvec(f*tw)*g
        if n==S+'UpLeg': GA[i]=arc(d(S+'UpLeg',S+'Leg'),w['ul'])
        if n==S+'Leg': GA[i]=arc(GA[p].apply(d(S+'Leg',S+'Foot')),w['ll'])*GA[p]
        if n==S+'Foot': GA[i]=I
WBIND=[GA[i]*gw[i] for i in range(len(rig.N))]
hip=(pos('upperleg01.L')+pos('upperleg01.R'))/2
MAP={'Hips':hip+[0,.045,0],'Spine':pos('spine04'),'Spine1':pos('spine03'),'Spine2':pos('spine02'),'Neck':pos('neck01'),'Head':pos('head')}
for S,c in (('Left','.L'),('Right','.R')):
    MAP|={S+'Shoulder':pos('clavicle'+c),S+'Arm':pos('upperarm01'+c),S+'ForeArm':pos('lowerarm01'+c),S+'Hand':pos('wrist'+c),S+'UpLeg':pos('upperleg01'+c),S+'Leg':pos('lowerleg01'+c),S+'Foot':pos('foot'+c),S+'ToeBase':(pos('toe2-1'+c)+pos('toe3-1'+c))/2}
    for f,q in (('Thumb',1),('Index',2),('Middle',3),('Ring',4),('Pinky',5)):
        for k in (1,2,3): MAP[S+f'Hand{f}{k}']=pos(f'finger{q}-{k}'+c)
XB=np.array([MAP[n] for n in rig.N])
# which of his bones every one of the many bones belongs to
def owner(b):
    c=b[:-2] if b[-2:] in ('.L','.R') else b; S='Left' if b.endswith('.L') else 'Right'
    if c in ('clavicle','shoulder01'): return S+'Shoulder'
    if c.startswith('upperarm'): return S+'Arm'
    if c.startswith('lowerarm'): return S+'ForeArm'
    if c.startswith(('wrist','metacarpal','finger')): return S+'Hand'
    if c.startswith('upperleg'): return S+'UpLeg'
    if c.startswith('lowerleg'): return S+'Leg'
    if c=='foot': return S+'Foot'
    if c.startswith('toe'): return S+'ToeBase'
    if c in ('root','pelvis','spine05'): return 'Hips'
    if c=='spine04': return 'Spine'
    if c=='spine03': return 'Spine1'
    if c in ('spine02','spine01','breast'): return 'Spine2'
    if c in ('neck01','neck02'): return 'Neck'
    return 'Head'
W52=np.zeros((len(V),len(rig.N)))
for b,w in WB.items(): W52[:,rig.at[owner(b)]]+=w
pickle.dump(dict(V=V,VP=VP,W=W52,WB=WB,T=T,G=G,RAW=RAW,XB=XB,WBIND=[r.as_quat() for r in WBIND],bones=rig.N,par=rig.P,K=K,foot=foot,RT={b:r.as_quat() for b,r in RT.items()},X=X,HD={b:hd(b) for b in par}),open('s1.pkl','wb'))
# ---------- a look
if __name__=='__main__':
    M=[]; 
    F,FT=G['body']; f,ft=tri(F,FT); v,f2,uu=corner(VP,f,ft,T); M.append((v,f2,uu,cv2.imread(H+'ara/package/assets/textures/skin_young_asian_male.jpg'),None))
    F,FT=G['helper-tights']; f,_=tri(F,FT); us,inv=np.unique(f,return_inverse=True); M.append((VP[us],inv.reshape(-1,3),np.zeros((len(us),2)),(90,140,90),None))
    for i in range(len(rig.N)): p=XB[i]; q=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1.]])*.012+p; M.append((q,np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]]),np.zeros((6,2)),(40,40,230),None)) if 0 else None
    c=np.array([0,.88,0]); I_=shots(M,[((4.3,1.0,0),c,26),((3,1.0,3),c,26),((0,1.0,-4.3),c,26),((.9,.95,.75),(.1,.80,.24),22)]); cv2.imwrite('../out/me2.jpg',np.hstack(I_))
