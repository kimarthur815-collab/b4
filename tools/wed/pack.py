# everything of the wedding -> m/d/wed.json and its pictures
import numpy as np,json,base64,os,shutil; from scipy.sparse import coo_matrix,diags; from scipy.spatial import cKDTree as KD; import props
OUT='/home/claude/b4/m/d/wed/'; os.makedirs(OUT,exist_ok=True); un=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); B=bytearray(); figs={}
def norm(V,T): F=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N=np.zeros_like(V); [np.add.at(N,T[:,j],F) for j in range(3)]; return un(N)
def strongest(W): o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w=w/w.sum(1,keepdims=True); q=np.floor(w*255+.5).astype(int); q[:,0]+=255-q.sum(1); return o,q
def verts(V,N,U,lay,J,W,lo,sp,ao=1.):
    b=np.zeros((len(V),24),np.uint8); p=np.zeros((len(V),4),np.uint16); p[:,:3]=np.clip((V-lo)/sp*65535+.5,0,65535); p[:,3]=np.clip(lay*65535+.5,0,65535); b[:,0:8]=p.view(np.uint8).reshape(-1,8); b[:,8:12]=np.clip(U*65535+.5,0,65535).astype(np.uint16).view(np.uint8).reshape(-1,4); n=np.zeros((len(V),4),np.int8); n[:,:3]=np.round(un(N)*127); n[:,3]=np.round(np.broadcast_to(ao,len(V))*127); b[:,12:16]=n.view(np.uint8); b[:,16:20]=J; b[:,20:24]=W; return b.tobytes()
def add(d):
    while len(B)%4: B.append(0)
    o=len(B); B.extend(d); return o
def order(F): # what is near in the list is near on her: quicker for the chip
    return F
# aP.w is one number from 0 to 1: with uWho.x=0 and floor(w+.5) only two sheets can be told apart, so it is scaled in the shader of the wedding by two
r=np.load('rig.npz'); V,T,W=r['V'],r['T'],r['W']; uv=np.load('uv.npz')['UL'].astype(float); s=np.load('sheet.npz')['s']; N=norm(V,T); U=np.stack([uv[...,0],1-uv[...,1]],-1)
# the underside of the skirt is never seen
c=V[T].mean(1); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); under=(c[:,1]<.06)&(un(fn)[:,1]<-.75); T,U,s=T[~under],U[~under],s[~under]; print('underside',under.sum())
k=np.concatenate([T.reshape(-1,1).astype(float),np.round(U.reshape(-1,2)*65535),np.repeat(s,3)[:,None]],1); q,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); vi=T.ravel()[i]; P=V[vi]; Nn=N[vi]; Uu=U.reshape(-1,2)[i]; La=np.repeat(s,3)[i].astype(float)*.5; Ww=W[vi]; F=inv.reshape(-1,3)
# the flowers go with her hands
ss=props.ss; b=props.bouquet(); flw=(b[2][:,0]<.5)&(b[2][:,1]<.25); aob=np.where(flw,.24+.76*ss(.034,.066,np.linalg.norm(b[0]-np.array([.163,.668,0]),axis=1)),.62); aob=aob*(.72+.28*ss(-.05,.04,b[0][:,1]-.668));  names=list(r['names']); m=len(names); wb=np.zeros((len(b[0]),m)); wb[:,names.index('RightHand')]=.5; wb[:,names.index('LeftHand')]=.5; F=np.concatenate([F,b[3]+len(P)]); P=np.concatenate([P,b[0]]); Nn=np.concatenate([Nn,b[1]]); Uu=np.concatenate([Uu,b[2]]); La=np.concatenate([La,np.full(len(b[0]),1.)]); Ww=np.concatenate([Ww,wb])
def skeleton(names,par,X): off=[(X[i]-(X[par[i]] if par[i]>=0 else 0)) for i in range(len(X))]; return dict(bones=list(map(str,names)),par=[int(a) for a in par],off=[round(float(v),6) for o in off for v in o],rest=[0,0,0,1]*len(X),ibm=[round(float(v),6) for p in X for v in (1,0,0,-p[0],0,1,0,-p[1],0,0,1,-p[2])],clips={},eye=[.05,.03,0])
def figure(name,P,N,U,L,W,F,sk,ao=1.):
    lo,sp=P.min(0)-1e-4,np.ptp(P,axis=0)+2e-4; j,w=strongest(W); v=add(verts(P,N,U,L,j,w,lo,sp,ao)); assert len(P)<65536; o=add(F.astype(np.uint16).tobytes()); figs[name]=dict(n=len(P),lo=[round(float(a),6) for a in lo],sp=[round(float(a),6) for a in sp],v=v,l=[[o,int(F.size)]],id=0,**sk); print(name,len(P),len(F))
sk=skeleton(names,r['par'],r['P']); figure('bride',P,Nn,Uu,La,Ww,F,sk,np.r_[np.ones(len(P)-len(b[0])),aob])
# ---------- the veil: smoothed, its weights from whatever lies under it
v=np.load('veil.npz'); x=v['x'].astype(float); pat=v['pat']; Fv=v['F']; NB,NA=v['shape']; E=np.concatenate([Fv[:,[0,1]],Fv[:,[1,2]],Fv[:,[2,0]]]); A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(x),)*2).tocsr(); A=((A+A.T)>0).astype(float); D=diags(1/np.asarray(A.sum(1)).ravel()); S=D@A
idx=np.arange(NA*NB).reshape(NB,NA); rim=np.concatenate([idx[0],idx[1:,-1],idx[-1,-2::-1],idx[-2:0:-1,0]]); isr=np.zeros(len(x),bool); isr[rim]=1; ring=np.zeros_like(x)
for _ in range(3): y=S@x; nxt=x+(y-x)*.62; nxt[rim]=x[rim]*.5+.25*(x[np.roll(rim,1)]+x[np.roll(rim,-1)]); x=nxt; y=S@x; nxt=x-(y-x)*.30; nxt[rim]=x[rim]; x=nxt
kd=KD(V); d,i=kd.query(x,1); push=np.clip(.0045-((x-V[i])*N[i]).sum(1),0,.01)*(d<.03); x+=N[i]*push[:,None]; x[:,1]=np.maximum(x[:,1],.0045)
wv=W[kd.query(x,4)[1]].mean(1); armb=[a for a,n in enumerate(names) if 'Hand' in n or 'ForeArm' in n]; sp2=names.index('Spine2'); wv[:,sp2]+=wv[:,armb].sum(1); wv[:,armb]=0; top=x[:,1]>.87; h=names.index('Head'); t=np.clip((x[:,1]-.84)/.05,0,1)[:,None]; wv=wv*(1-t); wv[:,h]+=t[:,0]
for _ in range(25): wv=S@wv
Nv=norm(x,Fv)
for _ in range(2): Nv=un(S@Nv)
if (Nv[(x[:,1]>.98)].mean(0)[1])<0: Nv=-Nv; Fv=Fv[:,::-1]
# along the edge, and how far from it
rp=pat[rim]; seg=np.linalg.norm(np.roll(rp,-1,0)-rp,axis=1); arc=np.r_[0,np.cumsum(seg)][:-1]; tot=seg.sum(); de=np.full(len(x),9.); al=np.zeros(len(x))
for a in range(len(rim)):
    p0,p1=rp[a],rp[(a+1)%len(rim)]; e=p1-p0; g=np.clip(((pat-p0)@e)/(e@e),0,1); dd=np.linalg.norm(pat-p0-g[:,None]*e,axis=1); c=dd<de; de[c]=dd[c]; al[c]=arc[a]+g[c]*seg[a]
TILE=.150; n_=round(tot/TILE); print('round the edge',round(tot,3),'times the pattern',n_); de[isr]=0
# where the end meets the beginning (at the front corner) the count must not run backwards: triangles that reach over get points of their own
al=al/tot; ft=al[Fv]; over=(ft.max(1)-ft.min(1)>.5); ex=np.unique(Fv[over][ft[over]<.5]); mp={int(a):len(x)+i for i,a in enumerate(ex)}; Fv=Fv.copy(); Fo=Fv[over]; Fv[over]=np.where(ft[over]<.5,np.vectorize(lambda a:mp.get(int(a),int(a)))(Fo),Fo); dup=lambda a:np.concatenate([a,a[ex]]); x,Nv,wv,de=map(dup,(x,Nv,wv,de)); al=np.concatenate([al,al[ex]+1]); free=np.clip(KD(V).query(x)[0]/.12,0,1)
figure('veil',x,Nv,np.stack([al/1.25,np.clip(de/.25,0,1)],-1),free,wv,Fv,sk); figs['veil']['tile']=int(n_)
st=props.stage(); sk3=skeleton(['Hips','Spine1','Head','Neck'],[-1,0,1,1],np.zeros((4,3))); w=np.zeros((len(st[0]),4)); w[:,0]=1; figure('hall',st[0],st[1],st[2],np.ones(len(st[0])),w,st[3],sk3,props.shade(st))
# petals that come down: the middle of each, and its corners as numbers of their own
rng=np.random.default_rng(4); Pp,Pn,Pu,Pj,Pw,Pf=[],[],[],[],[],[]; u,vv=np.meshgrid([-1,0,1],[0,.5,1.],indexing='ij'); pt=props.grid(np.stack([u*.62*np.sin(np.pi*(.2+.6*vv)),.30*np.abs(u)**2+.25*(vv-.5)**2*4-.2,(vv-.5)*1.7],-1),np.stack([(u+1)/2,vv],-1),'petal')
for i in range(170): Pf.append(pt[3]+i*9); Pp.append(np.repeat(np.array([[rng.uniform(19.5,26.5),rng.uniform(0,3.1),rng.normal(0,1.05)]]),9,0)); Pn.append(pt[1]); Pu.append(pt[2]); Pj.append(np.repeat(rng.integers(0,256,(1,4)),9,0)); Pw.append(np.concatenate([np.clip(pt[0]*127.5+127.5,0,255),np.full((9,1),128)],1).astype(int))
Pp,Pn,Pu,Pj,Pw,Pf=map(np.concatenate,(Pp,Pn,Pu,Pj,Pw,Pf)); lo,sp=np.array([19.,0.,-4.]),np.array([8.,3.1,8.]); v_=add(verts(Pp,Pn,Pu,np.ones(len(Pp)),Pj,Pw,lo,sp)); o_=add(Pf.astype(np.uint16).tobytes()); figs['petals']=dict(n=len(Pp),lo=lo.tolist(),sp=sp.tolist(),v=v_,l=[[o_,int(Pf.size)]],id=0,**sk3)
json.dump(dict(bulbs=[c for b in props.BULBS for c in b],figs=figs,data=base64.b64encode(bytes(B)).decode()),open(OUT+'wed.json','w'),separators=(',',':')); [shutil.copy(f'{f}.webp',OUT) for f in ('t0c','t0n','t1c','t1n','t2c','t2n','lace')]; print(sum(os.path.getsize(OUT+f) for f in os.listdir(OUT))//1024,'KB')
