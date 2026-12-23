# all parts -> one light figure with a picture sheet of its own
from see import *; import pickle,time,ctypes as C_,xatlas,meshoptimizer as mo
from scipy.spatial import cKDTree; from scipy.spatial.transform import Rotation as Ro; from scipy.ndimage import distance_transform_edt as edt
from lib2 import scene,nb; import rig
t0=time.time(); S=pickle.load(open('s1.pkl','rb')); Q=pickle.load(open('hood1.pkl','rb')); H0=pickle.load(open('hood0.pkl','rb')); V,VP,G,T,RAW=S['V'],S['VP'],S['G'],S['T'],S['RAW']; eye=H0['eye']; RES=1024; NBON=len(S['bones']); at={n:i for i,n in enumerate(S['bones'])}
src=open('stage1.py').read(); i=src.index('def owner(b):'); exec(src[i:src.index("W52=np.zeros")])
def to52(W,B): o=np.zeros((len(W),NBON)); [o.__setitem__((slice(None),at[owner(b)]),o[:,at[owner(b)]]+W[:,k]) for k,b in enumerate(B)]; return o/np.maximum(o.sum(1,keepdims=True),1e-9)
def simple(P,F,n,err=.05,lock=0):
    d=np.zeros(F.size,np.uint32); r=np.zeros(1,np.float32); k=mo.simplify(d,F.astype(np.uint32).ravel(),np.ascontiguousarray(P.astype(np.float32)),target_index_count=n*3,target_error=err,options=lock,result_error=r); return d[:k].reshape(-1,3).astype(np.int64),float(r[0])
def compact(F,*A): u,i=np.unique(F,return_inverse=True); return i.reshape(-1,3),[a[u] for a in A]
def sub(P,F,FT,U,*A): v,f2,u=corner(P,F,FT,U); i=np.unique((F.astype(np.int64)*10**6+FT).ravel(),return_index=True)[1]; k=F.ravel()[i]; return v,f2,u,[a[k] for a in A]
skin=cv2.imread(A+'textures/skin_young_asian_male.jpg'); suit=cv2.imread(A+'textures/outfit_male_casualsuit01.jpg')
PARTS=[] # name, high (P,F,N, uv, picture), light (P,F), weights at light, share of the sheet
WB=np.stack([S['WB'][b] for b in S['WB']],1); W52=S['W']; F,FT=tri(*G['body']); c=VP[F].mean(1); cr=V[F].mean(1)
# ---------- face: what can be seen in the hood
fm=(cr[:,1]>eye[1]-.195)&(cr[:,0]>eye[0]-.095)&(np.abs(cr[:,2])<.10)&(cr[:,1]<eye[1]+.095)
# nothing from inside the mouth
inner=scene(VP,F); n_=nz(np.cross(VP[F[:,1]]-VP[F[:,0]],VP[F[:,2]]-VP[F[:,0]])); hits=np.zeros(len(F),int); rn=np.random.default_rng(4)
for _ in range(24): d=nz(n_*1.02+nz(rn.normal(size=n_.shape))); hits+=inner.run((c+n_*3e-4).astype(np.float32),d.astype(np.float32),output=True)['primID']<0
fm&=hits>0
def body_part(name,mask,n,share,**k):
    f,ft=F[mask],FT[mask]; f2,(P,w)=compact(f,VP,W52); L,e=simple(P,f2,n,.03); print(name,len(f),'->',len(L),round(e,4)); N=normals(VP,F); v,ff,u,(nn,)=sub(VP,f,ft,T,N); PARTS.append(dict(name=name,hp=v,hf=ff,hn=nn,hu=u,pic=skin,lp=P,lf=L,w=w,share=share,**k))
body_part('face',fm,2300,2.1)
for s,sg in (('L',-1),('R',1)):
    a,b,w_=H0['ARM'][s]; e2=nz(w_-b); al=(cr-w_)@e2; body_part('hand'+s,(al>-.03)&(cr[:,2]*sg>.25)&(np.linalg.norm(cr-w_,axis=1)<.25),720,1.15)
# ---------- eyes
P,m,r=dress(RAW,'eyes_high-poly'); foot=S['foot']; K=S['K']; game=lambda P: np.c_[P[:,2],P[:,1]-foot,-P[:,0]]*K+[0,.022,0]
P=game(P)
for sg in (-1,1): # the eyes look a little down, not up under the lids
    on=P[:,2]*sg>0; c0=(P[on].min(0)+P[on].max(0))/2; q_=P[on]-c0; g_=np.radians(-6.5); P[on]=c0+np.c_[q_[:,0]*np.cos(g_)-q_[:,1]*np.sin(g_),q_[:,0]*np.sin(g_)+q_[:,1]*np.cos(g_),q_[:,2]]
f,ft=tri(r['faceVerts'].reshape(-1,4).astype(int),r['faceUVs'].reshape(-1,4).astype(int)); U=r['uvs'].reshape(-1,2); uc=U[ft].mean(1); front=(P[f].mean(1)[:,0]>eye[0]-.006)&~((uc[:,0]>.86)&(uc[:,1]<.14)); epic=cv2.imread(A+'textures/eyes_brown.png',-1); epic=epic[...,:3] if epic.shape[2]==3 else (epic[...,:3]*(epic[...,3:]/255.)+np.array([225,228,232])*(1-epic[...,3:]/255.)).astype('u1')
v,ff,u,(nn,)=sub(P,f[front],ft[front],U,normals(P,f)); f2,(Pl,)=compact(f[front],P); L,e=simple(Pl,f2,260,.05); w=np.zeros((len(Pl),NBON)); w[:,at['Head']]=1; PARTS.append(dict(name='eyes',hp=v,hf=ff,hn=nn,hu=u,pic=epic,lp=Pl,lf=L,w=w,share=2.6)); print('eyes',len(ff),'->',len(L),'epic',epic.shape)
# ---------- trousers and shoes
P,m,r=dress(RAW,'outfit_male_casualsuit01'); P=game(P); R3=r['refs'].reshape(-1,3); W3=r['weights'].reshape(-1,3); w139=np.einsum('nk,nkb->nb',W3,WB[R3]); w139=np.clip(w139,0,None); w139/=w139.sum(1,keepdims=True)
f,ft=tri(r['faceVerts'].reshape(-1,4).astype(int),r['faceUVs'].reshape(-1,4).astype(int)); U=r['uvs'].reshape(-1,2); uc=U[ft].mean(1); yy=1-uc[:,1]
jeans=(uc[:,0]>.355)&(uc[:,0]<.72); shoe=((uc[:,0]<.31)&(yy<.31))|((uc[:,0]>.72)&(yy<.20)); B=list(S['WB']); PP=np.zeros_like(P)
for k,b in enumerate(B):
    if w139[:,k].max()>1e-4: PP+=w139[:,k:k+1]*(Ro.from_quat(S['RT'][b]).apply(P-S['HD'][b])+S['X'][b])
w=to52(w139,B); hem=Q['p'][Q['rim']&(np.abs(Q['p'][:,1]-np.percentile(Q['p'][Q['rim']][:,1],20))<.06)&(Q['aw']<.3)][:,1]; print('hem at',hem.min().round(3),hem.max().round(3),'trousers',jeans.sum(),'shoes',shoe.sum())
jeans&=PP[f].mean(1)[:,1]<hem.max()+.045
hn=normals(PP,f); q=np.clip((PP[:,1]-(hem.min()-.006))/.022,0,1); PP=PP-hn*(q*q*(3-2*q)*.030)[:,None]
f2,(Pl,wl)=compact(f[jeans],PP,w); L,e=simple(Pl,f2,1500,.05); v,ff,u,(nn,)=sub(PP,f[jeans],ft[jeans],U,normals(PP,f)); PARTS.append(dict(name='jeans',hp=v,hf=ff,hn=nn,hu=u,pic=suit,lp=Pl,lf=L,w=wl,share=.62)); print('jeans',len(ff),'->',len(L),round(e,4))
P,m,r=dress(RAW,'shoes_shoes05'); P=game(P); w139=np.einsum('nk,nkb->nb',r['weights'].reshape(-1,3),WB[r['refs'].reshape(-1,3)]); w139=np.clip(w139,0,None); w139/=w139.sum(1,keepdims=True); PP=np.zeros_like(P)
for k,b in enumerate(B):
    if w139[:,k].max()>1e-4: PP+=w139[:,k:k+1]*(Ro.from_quat(S['RT'][b]).apply(P-S['HD'][b])+S['X'][b])
w=to52(w139,B); f,ft=tri(r['faceVerts'].reshape(-1,4).astype(int),r['faceUVs'].reshape(-1,4).astype(int)); U=r['uvs'].reshape(-1,2); L,e=simple(PP,f,520,.05); v,ff,u,(nn,)=sub(PP,f,ft,U,normals(PP,f)); PARTS.append(dict(name='shoes',hp=v,hf=ff,hn=nn,hu=u,pic=cv2.imread(A+'textures/outfit_shoes05.jpg'),lp=PP,lf=L,w=w,share=.42)); print('shoes',len(ff),'->',len(L),'lowest',PP[:,1].min().round(3))
# ---------- the sweatshirt
p,t=Q['p'],Q['t']; wh=to52(Q['W'],Q['B']); L,e=simple(p,t,5600,.02); print('hoodie',len(t),'->',len(L),round(e,4)); PARTS.append(dict(name='hoodie',hp=p,hf=t,hn=normals(p,t),hu=np.zeros((len(p),2)),pic=None,lp=p,lf=L,w=wh,share=1.,m=Q['m'],v=Q['v'],tag=Q['tag'],aw=Q['aw'],hw=Q['hw'],tor=Q['tor']))
def tube(P,r,K=8,cap=True):
    P=np.array(P,float); r=np.broadcast_to(r,(len(P),)); T_=np.gradient(P,axis=0); T_=nz(T_); V_=[];N_=[]; a=nz(np.cross(T_[0],[.31,.1,.95])); 
    for i in range(len(P)): a=nz(a-T_[i]*(a@T_[i])); b=np.cross(T_[i],a); th=np.arange(K)/K*2*np.pi; d=np.cos(th)[:,None]*a+np.sin(th)[:,None]*b; V_.append(P[i]+d*r[i]); N_.append(d)
    F_=[[i*K+k,i*K+(k+1)%K,(i+1)*K+k] for i in range(len(P)-1) for k in range(K)]+[[i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k] for i in range(len(P)-1) for k in range(K)]; V_,N_=np.vstack(V_),np.vstack(N_); F_=np.array(F_)
    if np.sum(np.cross(V_[F_[:,1]]-V_[F_[:,0]],V_[F_[:,2]]-V_[F_[:,0]])*N_[F_[:,0]])<0: F_=F_[:,::-1]
    return V_,F_,N_
# ---------- inside of the hood: a lining, and the thick edge around the face
nh=normals(p,t); tc=Q['v'][t].mean(1); lm=(tc[:,0]>eye[0]-.20)&(tc[:,1]>eye[1]-.20)&(np.abs(tc[:,2])<.17)&(Q['aw'][t].mean(1)<.3)&((tc[:,1]>eye[1]-.135)|(tc[:,0]>eye[0]-.10)); f2,(Pi,wi,ni,vi)=compact(t[lm],p,wh,nh,Q['v']); Pi=Pi-ni*.0045; f2=f2[:,::-1]; L,e=simple(Pi,f2,620,.03); PARTS.append(dict(name='lining',hp=Pi,hf=f2,hn=-ni,hu=np.zeros((len(Pi),2)),pic=None,lp=Pi,lf=L,w=wi,share=.7,v=vi)); print('lining',lm.sum(),'->',len(L))
ue=H0['ue']; ed=np.sort(np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]],1); uq,cn=np.unique(ed,axis=0,return_counts=True); be=uq[cn==1]; be=be[(Q['v'][be].mean(1)[:,1]>eye[1]-.21)&(Q['aw'][be].mean(1)<.3)]; nxt={}
for a_,b_ in be: nxt.setdefault(a_,[]).append(b_); nxt.setdefault(b_,[]).append(a_)
s0=be[0][0]; loop=[s0]; prev=-1
while True:
    c_=[x for x in nxt[loop[-1]] if x!=prev]; prev=loop[-1]; x=c_[0]
    if x==s0 or len(loop)>4000: break
    loop.append(x)
loop=np.array(loop); PL=p[loop]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([PL,PL[:1]]),axis=0),axis=1))]; q=np.linspace(0,d[-1],57); PL=np.vstack([PL,PL[:1]]); R_=np.stack([np.interp(q,d,PL[:,k]) for k in range(3)],1); R_[:-1]=(R_[:-1]+np.roll(R_[:-1],1,0)*.5+np.roll(R_[:-1],-1,0)*.5)/2; R_=R_[:-1]
for k in range(14): R_=R_+(.5 if k%2==0 else -.53)*((np.roll(R_,1,0)+np.roll(R_,-1,0))*.5-R_)
R_=np.vstack([R_,R_[:1]]); R_-=nh[loop][np.searchsorted(d,q).clip(0,len(loop)-1)]*.0022; a,b,n=tube(R_,.0052,6); i=cKDTree(p).query(a)[1]; PARTS.append(dict(name='edge',hp=a,hf=b,hn=n,hu=np.zeros((len(a),2)),pic=None,lp=a,lf=b,w=wh[i],share=.8)); print('opening',round(d[-1],3),'m around, faces',len(b))
# ---------- the cords of the hood: they hang from two holes beside the opening
hs=scene(p,t); Vc,Fc,Nc,Wc=[],[],[],[]; k0=0
for sg in (-1,1):
    pts=[]; z0=.040*sg; ys=np.linspace(eye[1]-.176,eye[1]-.176-(.205 if sg>0 else .185),15)
    for j,y in enumerate(ys):
        z=z0+sg*(.012*np.sin(j*.35)+.0018*j*.6)*(1 if sg>0 else .8); h=hs.run(np.array([[1.,y,z]],np.float32),np.array([[-1.,0,0]],np.float32),output=True); x=1-h['tfar'][0]; pts.append([x+.0045,y,z])
    pts=np.array(pts); pts[:,0]=np.convolve(np.pad(pts[:,0],2,'edge'),np.ones(5)/5,'valid'); rr=np.full(15,.0030); rr[-3:]=.0042; a,b,n=tube(pts,rr,7); Vc.append(a); Fc.append(b+k0); Nc.append(n); k0+=len(a); d,i=cKDTree(p).query(a); Wc.append(wh[i])
Pc,Fc,Nc,Wc=np.vstack(Vc),np.vstack(Fc),np.vstack(Nc),np.vstack(Wc); PARTS.append(dict(name='cords',hp=Pc,hf=Fc,hn=Nc,hu=np.zeros((len(Pc),2)),pic=None,lp=Pc,lf=Fc,w=Wc,share=.9))
# ---------- the torch in the right hand, along the way the thumb side looks when the forearm is raised: it lies across the palm
hd=lambda n: S['X'][n]; k=[hd(f'finger{q}-1.R') for q in (2,3,4,5)]; ax=nz(k[3]-k[0]); wr=hd('wrist.R'); mid=(k[1]+k[2])/2; fin=nz(mid-wr); up=np.cross(ax,fin); tip=hd('finger3-3.R'); up=up if (tip-mid)@up>0 else -up; cen=mid+up*.026-fin*.004
prof=[(-.062,.0),(-.062,.0150),(-.055,.0165),(.050,.0165),(.060,.0215),(.088,.0225),(.088,.0190),(.082,.0)]; K=14; a=nz(np.cross(ax,[.3,.2,.9])); b=np.cross(ax,a); Vt=[];Nt=[];
for q,(h_,ra) in enumerate(prof): th=np.arange(K)/K*2*np.pi; d=np.cos(th)[:,None]*a+np.sin(th)[:,None]*b; Vt.append(cen+ax*h_+d*ra); Nt.append(np.where(np.arange(K)[:,None]>=0,d if 0<q<6 else np.repeat((ax*(1 if q>5 else -1))[None],K,0),0))
Vt,Nt=np.vstack(Vt),np.vstack(Nt); Ft=np.array([[q*K+e,q*K+(e+1)%K,(q+1)*K+e] for q in range(len(prof)-1) for e in range(K)]+[[q*K+(e+1)%K,(q+1)*K+(e+1)%K,(q+1)*K+e] for q in range(len(prof)-1) for e in range(K)]); g_=np.cross(Vt[Ft[:,1]]-Vt[Ft[:,0]],Vt[Ft[:,2]]-Vt[Ft[:,0]]); Ft=Ft if np.sum(g_*Nt[Ft[:,0]])>0 else Ft[:,::-1]; Ft=Ft[np.linalg.norm(np.cross(Vt[Ft[:,1]]-Vt[Ft[:,0]],Vt[Ft[:,2]]-Vt[Ft[:,0]]),axis=1)>1e-9]; wt=np.zeros((len(Vt),NBON)); wt[:,at['RightHand']]=1; LENS=cen+ax*.084; PARTS.append(dict(name='torch',hp=Vt,hf=Ft,hn=Nt,hu=np.zeros((len(Vt),2)),pic=None,lp=Vt,lf=Ft,w=wt,share=.9,ax=ax,cen=cen))
# ---------- the telephone in the left hand, on a bone of its own so that it can be put away
k=[hd(f'finger{q}-1.L') for q in (2,3,4,5)]; ax2=nz(k[0]-k[3]); wl=hd('wrist.L'); mid=(k[1]+k[2])/2; fin2=nz(mid-wl); up2=np.cross(ax2,fin2); tip=hd('finger3-3.L'); up2=up2 if (tip-mid)@up2>0 else -up2; cp=mid+up2*.022+fin2*.045; e3=[fin2,ax2-fin2*(ax2@fin2),up2]; e3=[nz(x) for x in e3]; sz=(.073,.0355,.0042); Vq=[];Fq=[];Nq=[]
for a_ in range(3):
    for sg in(-1,1):
        o=[q for q in range(3) if q!=a_]; b0=len(Vq); 
        for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): Vq.append(cp+e3[a_]*sz[a_]*sg+e3[o[0]]*sz[o[0]]*x+e3[o[1]]*sz[o[1]]*y); Nq.append(e3[a_]*sg)
        f_=[[b0,b0+1,b0+2],[b0,b0+2,b0+3]]; n1=np.cross(np.array(Vq[b0+1])-Vq[b0],np.array(Vq[b0+2])-Vq[b0]); Fq+=f_ if n1@(e3[a_]*sg)>0 else [x[::-1] for x in f_]
Vq,Nq,Fq=np.array(Vq),np.array(Nq),np.array(Fq); wq=np.zeros((len(Vq),NBON+1)); wq[:,NBON]=1; PARTS.append(dict(name='phone',hp=Vq,hf=Fq,hn=Nq,hu=np.zeros((len(Vq),2)),pic=None,lp=Vq,lf=Fq,w=wq,share=.8))
pickle.dump(dict(PARTS=PARTS,LENS=LENS,phone=cp),open('parts.pkl','wb')); print('light faces',sum(len(q['lf']) for q in PARTS),round(time.time()-t0,1))
M=[]; col=dict(face=(140,170,210),handL=(140,170,210),handR=(140,170,210),eyes=(230,230,230),jeans=(90,70,60),shoes=(40,40,40),hoodie=(80,80,84),cords=(150,150,150),lining=(60,60,64),edge=(90,90,94),torch=(40,40,40),phone=(20,20,20))
for q in PARTS: f2,(P,)=compact(q['lf'],q['lp']); M.append((P,f2,np.zeros((len(P),2)),col[q['name']],None))
c=np.array([0,.9,0]); d=np.array([0,1.35,0]); I_=shots(M,[((3.9,1.1,.6),c,28),((1.7,1.55,.5),(0,1.5,0),24),((1.1,.95,1.2),(.1,.85,.2),20),((-3.,1.5,-2.),d,22)],w=460,h=760); cv2.imwrite('../out/me5.jpg',np.hstack(I_))
