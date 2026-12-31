# alive.py : two of them as they were, and what they left behind, as figures of the game itself -> m/d/then.json, m/x/m6.json, m/x/tm6.json. /home/claude/bl/venv/bin/python alive.py [far]: every net thinner
import sys,json,base64,io,ctypes as C_; ARG=sys.argv[1:]; sys.argv=['alive.py']
from folks import *; import cv2,astc_encoder as ae,meshoptimizer as mo; from PIL import Image
_s=open(HERE+'long_.py').read(); exec(_s[_s.index('def at_wall'):_s.index('def crouch')]) # he counts, his face on his arms
REPO='/home/claude/b4/m/'; S_=1024; SHEET=[np.zeros((S_,S_,4),np.float32) for _ in range(4)]; NORM=[np.dstack([np.full((S_,S_),.5),np.full((S_,S_),.5),np.full((S_,S_),.8),np.zeros((S_,S_))]).astype(np.float32) for _ in range(4)] # colour as it is and shade; the dent, how rough, how much is skin
rng=np.random.default_rng(3)
def cloud(n,f,k=4,seed=1): g=np.random.default_rng(seed); o=np.zeros((n,n),np.float32); a=1.; t=0; [(o.__iadd__(a*cv2.resize(g.random((min(n,int(f*2**i)+2),)*2).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC))) for i,a in ((i,.5**i) for i in range(k))]; o-=o.min(); return o/o.max()
def tile(l,r,rgb,nor=None,rough=.8,skin=0.): # r: x0 y0 x1 y1. rgb: 0..1 as light, not as film
    x0,y0,x1,y1=r; SHEET[l][y0:y1,x0:x1,:3]=cv2.resize(rgb.astype(np.float32),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); SHEET[l][y0:y1,x0:x1,3]=.94
    n=NORM[l][y0:y1,x0:x1]; n[...,2]=rough if np.isscalar(rough) else cv2.resize(rough,(x1-x0,y1-y0)); n[...,3]=skin
    if nor is not None: q=cv2.resize(nor.astype(np.float32),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); n[...,0]=q[...,0]; n[...,1]=q[...,1]
def film(f,tint=(1,1,1),grey=0.): # a picture of the wardrobe, as light
    a=cv2.imread(TX+f,-1); rgb=(a[...,2::-1]/255.)**2.2; l=rgb@np.array([.3,.6,.1]); rgb=(rgb*(1-grey)+l[...,None]*grey)*np.array(tint); return rgb,(a[...,3]/255. if a.shape[2]==4 else None)
def dents(f,k=1.):
    p=TX+f.rsplit('.',1)[0]+'_normal.jpg'
    if not os.path.exists(p): return None
    a=cv2.imread(p)/255.; return np.dstack([.5+(a[...,2]-.5)*k,.5-(a[...,1]-.5)*k])
def fill(rgb,near): # what lies between the pieces takes the colour of the next piece, so that no black creeps in at the edges
    m=near.astype(np.uint8); q=(np.clip(rgb,0,1)**.5*255).astype(np.uint8); d=cv2.distanceTransform(1-m,cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL) if False else None; return (cv2.inpaint(q,1-m,3,cv2.INPAINT_TELEA)/255.)**2
def corners(V,F,FT,T,rect,crop=(0,0,1,1)): # places and pictures of every corner that differs; pictures lie in their part of the sheet
    q=np.stack([F.ravel(),FT.ravel()],1); uq,inv=np.unique(q,axis=0,return_inverse=True); t=T[uq[:,1]].astype(float).copy(); t[:,1]=1-t[:,1]; t=(t-np.array(crop[:2]))/(np.array(crop[2:])-np.array(crop[:2])); x0,y0,x1,y1=rect; t=np.clip(t,0,1)*[x1-x0-2,y1-y0-2]+[x0+1,y0+1]; return uq[:,0],t/S_,inv.reshape(-1,3)
def smooth(V,F): n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); o=np.zeros_like(V); [np.add.at(o,F[:,i],n) for i in range(3)]; return o/np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-12)
B=bytearray()
def put(a):
    while len(B)%4: B.append(0)
    p=len(B); B.extend(a.tobytes()); return p
def thin(V,N,U,L,F,n,err,op=0):
    if len(F)<=n: return F
    at=np.c_[U*1.,N*.5,L[:,None]*4.].astype(np.float32); d=np.zeros(F.size,np.uint32); e=np.zeros(1,np.float32); k=mo.simplify_with_attributes(d,F.astype(np.uint32).ravel(),V.astype(np.float32),at,np.array([.02,.02,.01,.01,.01,.1],np.float32),index_count=C_.c_size_t(F.size),vertex_count=C_.c_size_t(len(V)),vertex_positions_stride=C_.c_size_t(12),vertex_attributes_stride=C_.c_size_t(24),attribute_count=C_.c_size_t(6),target_index_count=C_.c_size_t(n*3),target_error=C_.c_float(err),options=C_.c_uint(op),result_error=e); print('   ',len(F),'->',k//3,'error',round(float(e[0]),4)); return d[:k].reshape(-1,3).astype(np.int64)
def pack(name,P,bones,par,X0,tall,id_,clips,lods,eye=(.045,.02,0)): # P: V N U layer W(corner x bone) F of every part
    n=0; Q=[[] for _ in range(6)]
    for V,N,U,l,W,F in P: [q.append(a) for q,a in zip(Q,(V,N,U,np.full(len(V),float(l-2*id_)),W,F+n))]; n+=len(V)
    V,N,U,L,W,F=map(np.concatenate,Q); V=V/tall; o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w=w/w.sum(1,keepdims=True); q=np.floor(w*255+.5).astype(int); q[:,0]+=255-q.sum(1)
    LO=[thin(V,N,U,L,F,lods[0],.004)]; LO+=[thin(V,N,U,L,LO[0],k,e) for k,e in zip(lods[1:],(.05,.2))]; od=np.zeros(LO[0].size,np.uint32); mo.optimize_vertex_cache(od,LO[0].astype(np.uint32).ravel(),LO[0].size,len(V)); LO[0]=od.reshape(-1,3).astype(np.int64)
    rm=np.full(len(V),-1); seq=[]
    for f in LO:
        for v in f.ravel():
            if rm[v]<0: rm[v]=len(seq); seq.append(v)
    seq=np.array(seq); LO=[rm[f] for f in LO]; V,N,U,L,o,q=V[seq],N[seq],U[seq],L[seq],o[seq],q[seq]; n=len(seq); assert n<65536
    lo=V.min(0); sp=np.maximum(V.max(0)-lo,1e-5); vb=np.zeros((n,24),np.uint8); vb[:,0:8]=np.c_[np.round((V-lo)/sp*65535),L*65535].astype(np.uint16).view(np.uint8).reshape(n,8); vb[:,8:12]=np.round(np.clip(U,0,1)*65535).astype(np.uint16).view(np.uint8).reshape(n,4); vb[:,12:16]=np.c_[np.round(N*127),np.zeros(n)].astype(np.int8).view(np.uint8); vb[:,16:20]=o.astype(np.uint8); vb[:,20:24]=q.astype(np.uint8)
    X=X0/tall; nb=len(bones); f=dict(n=n,lo=lo.round(6).tolist(),sp=sp.round(6).tolist(),v=put(vb),l=[[put(t.astype(np.uint16)),int(t.size)] for t in LO],bones=bones,par=par,id=id_,eye=list(eye),own=1)
    f['off']=np.array([X[i]-X[p] if p>=0 else X[i] for i,p in enumerate(par)]).round(6).ravel().tolist(); f['rest']=[0,0,0,1]*nb; f['ibm']=np.array([np.c_[np.eye(3),-x].ravel() for x in X]).round(6).ravel().tolist(); f['clips']={}
    from scipy.spatial.transform import Rotation as Ro
    for k,(R,h) in clips.items(): Ql=np.array([Ro.from_matrix(R[p].T@R[i] if p>=0 else R[i]).as_quat() for i,p in enumerate(par)]); f['clips'][k]=dict(o=put(np.round(Ql*32767).astype(np.int16)),p=put((np.asarray(h)/tall).astype(np.float32)),f=1,d=1,s=0,loop=True)
    print(name,'corners',n,'faces',[len(t) for t in LO]); return f
def dressed(m,spots,gone=(),off_=lambda n,F:None): # spots: part -> (layer, place in the sheet[, piece of the picture])
    P=[]; hid=np.zeros(len(m.V),bool)
    for n,q in m.parts.items():
        d=q.get('hide')
        if d is not None and not n.startswith('hair'): hid[d if d.dtype!=np.uint8 else np.nonzero(d[:len(hid)])[0]]=True
    if any(n.startswith('shoes') for n in m.parts): hid|=m.W[:,[AT[a+b] for a in ('Left','Right') for b in ('Foot','ToeBase')]].sum(1)>.6
    for n,q in m.parts.items():
        if n in gone: continue
        F,T=facets(q); 
        if n=='body': k=~hid[F].any(1); F,T=F[k],T[k]
        k=off_(n,F)
        if k is not None: F,T=F[~k],T[~k]
        l,r=spots[n][:2]; N_=smooth(np.asarray(q['V']),facets(q)[0]); v,t,f=corners(q['V'],F,T,np.asarray(q['T']),r,*(spots[n][2:3])); P.append((np.asarray(q['V'])[v],N_[v],t,l,np.asarray(q['W'])[v],f)); print('  ',n,len(f))
    return P
def posed(m,pose): # turns of the bones and where the hips are, the feet on the floor
    R,h=m.rest(); q=pose(m,R,h); h=h if q is None else q; X=m.fk(R,h); low=min(m.skin_(R,X,k)[np.unique(q_['F'])][:,1].min() for k,q_ in m.parts.items() if not k.startswith('hair') and not (k=='body' and any(n.startswith('shoes') for n in m.parts))); return R,h-np.array([0,low,0])
FIG={}
# ---------- the tall one, while he was somebody people looked up to because of his height
def him():
    c,h,sh='outfit_male_casualsuit05','hair_short02','shoes_shoes05'; m=Man(1.94,ok({MALE:1,YM+'averagemuscle-minweight':.8}),(c,h,sh)); at={c:(0,(0,0,1024,1024)),'body':(1,(0,0,640,640)),h:(1,(640,0,1024,384)),sh:(1,(640,384,1024,768))}
    a,_=film(c+'.jpg',(1.15,1.18,1.15)); blue=np.clip((a[...,2]-a[...,0])*6,0,1)[...,None]; g=(a@np.array([.3,.6,.1]))[...,None]; a=a*(1-blue)+(a*.45+g*np.array([.50,.55,.66])*.55)*.62*blue; near=(a.max(2)>.004); near=cv2.erode(near.astype(np.uint8),np.ones((3,3),np.uint8))>0; tile(0,at[c][1],fill(a,near),dents(c+'.jpg'),.86)
    a,_=film('skin_young_asian_male_bare.jpg',(.74,.70,.68)); tile(1,at['body'][1],a,None,.52,.46); a,al=film(h+'.png',(.16,.15,.15),.6); tile(1,at[h][1],fill(a,al>.6),None,.42); a,_=film(m.parts[sh]['tex'],(.45,.45,.45),.5); tile(1,at[sh][1],a,None,.6)
    al=np.asarray(al); T=m.parts[h]; F,U=facets(T); t=np.asarray(T['T'])[U]; g=al[np.clip(((1-t[...,1])*al.shape[0]).astype(int),0,al.shape[0]-1),np.clip((t[...,0]*al.shape[1]).astype(int),0,al.shape[1]-1)]
    P=dressed(m,at,off_=lambda n,F_:(g.max(1)<.30) if n==h else None); FIG['him']=pack('him',P,BONES,PAR,m.X0,1.94,0,dict(wall=posed(m,at_wall),stand=posed(m,lambda m,R,h:(m.reach(R,h,'Left',(.02,h[1]-.10,-.24),(-.8,1.1,-.5)),m.reach(R,h,'Right',(.02,h[1]-.10,.24),(-.8,1.1,.5)),h)[-1])),(14000,4600,1500)); FIG['him']['size']=1.94
# ---------- the father, straight out of the ring
def kneels(m,R,h): # down on his knees, and what he holds in his lap is much too small
    h=np.array([-.10,.355,0]); y=m.X0[AT['LeftFoot']][1]; [m.reach(R,h,S,(-.30,y*.72,q*.125),(1.2,.10,q*.20),leg=True) for S,q in (('Left',-1),('Right',1))]; [m.turn(R,S+'Foot',arc(R[AT[S+'Foot']]@(m.X0[AT[S+'ToeBase']]-m.X0[AT[S+'Foot']]),(-.10,-.09,q*.02))) for S,q in (('Left',-1),('Right',1))]
    bend(m,R,.62); m.turn(R,'Neck',about([0,0,1],-.34)); m.turn(R,'Head',about([0,0,1],-.40)); m.reach(R,h,'Left',(.335,.43,-.105),(-.10,.30,-.62)); m.reach(R,h,'Right',(.335,.43,.105),(-.10,.30,.62)); return h
def runs(m,R,h): # as fast as he can
    h=h+np.array([0,-.075,0]); feet(m,R,h,(.50,.16,-.09,.05),(-.52,.30,.09,-.10)); bend(m,R,.34); m.turn(R,'Head',about([0,0,1],.22)); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(-.20,y-.34,-.30),(-.62,y-.18,-.42)); m.reach(R,h,'Right',(.42,y-.12,.12),(.02,y-.46,.44)); return h
def ball_(c,r,q,d,s_,a,n=18): # a stretched ball: corners and faces. q along the side, the knuckles, the back of the hand
    th=np.linspace(0,np.pi,n//2+1); ph=np.linspace(0,2*np.pi,n,endpoint=False); V=np.array([[math.sin(t)*math.cos(p),math.cos(t),math.sin(t)*math.sin(p)] for t in th for p in ph])*r*np.array(q); F=[]; M_=np.stack([s_,d,a],1)
    for i in range(len(th)-1):
        for j in range(n): x,y,z,w=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j; F+=[[x,z,y],[x,w,z]]
    t=np.array([[p/(2*np.pi),k/np.pi] for k in th for p in ph]); return (V+np.array(c))@M_.T,np.array(F),t
def dad():
    m=fighter(1.79,'hair_short01'); h,sh='hair_short01','shoes_shoes06'; at={'body':(2,(0,0,1024,1024)),h:(3,(0,0,512,512)),sh:(3,(512,0,1024,512)),'trunks':(3,(0,512,512,1024))}
    a,_=film('skin_young_asian_male_bare.jpg',(.52,.47,.44)); sweat=cloud(1024,14,5,5); tile(2,at['body'][1],a*(.86+.22*sweat[...,None]),None,(.50-.20*sweat).astype(np.float32),.46); a,al=film(h+'.png',(.55,.52,.52),.5); tile(3,at[h][1],fill(a,al>.6),None,.36); a,_=film(m.parts[sh]['tex'],(.20,.20,.20),.8); tile(3,at[sh][1],a,None,.5)
    c=cloud(512,5,5,7); tile(3,at['trunks'][1],np.array([.33,.325,.31])*(.72+.34*c[...,None]),None,.50); c=cloud(512,9,5,8); red=np.array([.30,.014,.018])*(.55+.62*c[...,None]); tile(3,(512,512,1024,960),red,None,.36); tile(3,(512,960,1024,1024),np.ones((8,8,3))*np.array([.56,.52,.46]),None,.7)
    T=m.parts['trunks']; V=np.asarray(T['V']); T['T']=np.c_[(np.arctan2(V[:,2],V[:,0])/(2*np.pi)+.5),(V[:,1]-V[:,1].min())/np.ptp(V[:,1])]; T['FT']=T['F']
    hand=m.W[:,[AT[a_+b_] for a_ in ('Left','Right') for b_ in ('Hand','F1','F2','F3','T1','T2','T3')]].sum(1)>.45; al=np.asarray(al); Th=m.parts[h]; F,U=facets(Th); t=np.asarray(Th['T'])[U]; g=al[np.clip(((1-t[...,1])*al.shape[0]).astype(int),0,al.shape[0]-1),np.clip((t[...,0]*al.shape[1]).astype(int),0,al.shape[1]-1)]
    P=dressed(m,at,off_=lambda n,F_:hand[F_].any(1) if n=='body' else (g.max(1)<.30) if n==h else None)
    for S,q in (('Left',-1),('Right',1)): # gloves: three balls and a cuff, tied to the hand
        w=m.X0[AT[S+'Hand']]; e=m.X0[AT[S+'ForeArm']]; d=u(w-e); f=m.X0[AT[S+'F1']]-w; pal=u(np.cross(d,[1.,0,0])) ; a_=u(np.array([0,1.,0])-d*d[1]); s_=np.cross(d,a_); W=np.zeros((1,len(BONES)),np.float32); W[0,AT[S+'Hand']]=1
        for c,r,k in (((0,.105,0),.080,(1.,1.12,.92)),((0,.050,-.012),.062,(1.,1.1,.9)),((-.062*(1 if (s_@np.array([1.,0,0]))<0 else -1),.075,-.028),.034,(.9,1.7,.95))): V,F,t=ball_(c,r,k,d,s_,a_); V=V+w; P.append((V,smooth(V,F),(t*[508,440]+[514,516])/S_,3,np.repeat(W,len(V),0),F))
        n=20; L_=[(-.075,.049),(-.060,.0535),(.020,.0545),(.034,.050)]; V=np.array([w+d*y+r*(math.cos(j/n*6.283)*s_+math.sin(j/n*6.283)*a_) for y,r in L_ for j in range(n)]); F=np.array([x for i in range(len(L_)-1) for j in range(n) for x in ([i*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n],[i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n])]); no=smooth(V,F); ax=V-w; ax=ax-np.outer(ax@d,d); F=F if (np.einsum('ij,ij->i',no,ax).mean()>0) else F[:,::-1]; P.append((V,smooth(V,F),np.full((len(V),2),[768,992])/S_,3,np.repeat(W,len(V),0),F))
    FIG['dad']=pack('dad',P,BONES,PAR,m.X0,1.79,1,dict(knee=posed(m,kneels),run=posed(m,runs)),(15000,5000,1600)); FIG['dad']['size']=1.79
# ---------- things that do not bend: a few bones that never move, so that they count as somebody
def thing(name,P,tall,spots): FIG[name]=pack(name,[(V,N,U,l,np.repeat(np.eye(4)[:1],len(V),0),F) for V,N,U,l,F in P],['Hips','Spine1','Neck','Head'],[-1,0,1,2],np.array([[0,0,0],[0,.25*tall,0],[0,.4*tall,0],[0,.5*tall,0]]),tall,0,dict(lie=(np.repeat(np.eye(3)[None],4,0),np.zeros(3))),spots); FIG[name]['size']=tall; FIG[name]['flat']=dict(boot=.62,brolly=.55)[name]
def left():
    # her boot. x ahead, y up
    z=np.load(HERE+'boot.npz'); V=z['V'].astype(float); F=z['F'].astype(int); print('boot',V.min(0),V.max(0)); V=np.c_[V[:,0],V[:,2],-V[:,1]]; V-=[(V[:,0].min()+V[:,0].max())/2,V[:,1].min(),(V[:,2].min()+V[:,2].max())/2]; N_=smooth(V,F); out=(np.einsum('ij,ij->i',N_,V-V.mean(0)).mean()>0); F=F if out else F[:,::-1]; N_=smooth(V,F); c=cloud(256,6,5,11); tile(1,(0,640,320,1024),np.array([.70,.36,.012])*(.60+.55*c[...,None]),None,(.24+.20*c).astype(np.float32)); t=np.c_[np.arctan2(V[:,2],V[:,0]+.02)/(2*np.pi)+.5,1-V[:,1]/V[:,1].max()]; thing('boot',[(V,N_,(t*[300,360]+[10,652])/S_,1,F)],float(V[:,1].max()),(5200,1500,500))
    # his umbrella, open, as it fell. it lies on its rim
    R,D,n,U,K=.52,.21,8,8,10
    def P_(q,r): a=q*n/(2*math.pi); f=a-math.floor(a); k=math.sin(math.pi*f); rr=R*r*(1-.085*k*r**3)*(math.cos(math.pi/n)/math.cos((f-.5)*2*math.pi/n))**(.55*r); return (rr*math.cos(q),D*(1-r**2.05)-.026*k*r*(1-.3*r),rr*math.sin(q))
    V=np.array([P_(j/(n*U)*2*math.pi,i/K) for i in range(K+1) for j in range(n*U)]); G=n*U; F=np.array([x for i in range(K) for j in range(G) for x in ([i*G+j,i*G+(j+1)%G,(i+1)*G+(j+1)%G],[i*G+j,(i+1)*G+(j+1)%G,(i+1)*G+j])]); N_=smooth(V,F); F,N_=(F,N_) if N_[:G].mean(0)[1]>0 else (F[:,::-1],-N_); c=cloud(256,5,5,12); tile(1,(320,768,704,1024),np.array([.27,.235,.18])*(.70+.40*c[...,None]),None,.55,.57); tile(1,(704,768,864,1024),np.ones((8,8,3))*.30,None,.28); tile(1,(864,768,1024,1024),np.array([.05,.026,.017])*np.ones((8,8,3)),None,.45)
    t=np.c_[.5+V[:,0]/R*.46,.5+V[:,2]/R*.46]*[380,252]+[322,770]; Q=[(V,N_,t/S_,1,F),(V-N_*.0015,-N_,t/S_,1,F[:,::-1])]
    def pipe(pts,r,spot,k=5):
        pts=np.array(pts,float); T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); a=np.cross(T[0],[.3,.1,.9]); a/=np.linalg.norm(a); V=[]
        for p,d in zip(pts,T): a=a-d*(a@d); a/=np.linalg.norm(a); b=np.cross(d,a); V+=[p+r*(math.cos(j/k*6.283)*a+math.sin(j/k*6.283)*b) for j in range(k)]
        V=np.array(V); F=np.array([x for i in range(len(pts)-1) for j in range(k) for x in ([i*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k],[i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k])]); c=np.repeat(pts,k,0); no=smooth(V,F); F=F if np.einsum('ij,ij->i',no,V-c).mean()>0 else F[:,::-1]; Q.append((V,smooth(V,F),np.full((len(V),2),spot)/S_,1,F))
    for k in range(n): a=k/n*2*math.pi; pipe([np.array(P_(a,r))-[0,.005,0] for r in np.linspace(.02,1.02,7)],.0026,(780,900),4); pipe([(0,D-.30,0),np.array(P_(a,.52))-[0,.006,0]],.0020,(780,900),3)
    pipe([(0,D+.05,0),(0,D-.60,0)],.005,(780,900)); pipe([(0,D-.60,0),(0,D-.70,0),(.012,D-.735,0),(.036,D-.748,0),(.060,D-.735,0),(.070,D-.705,0)],.011,(940,900),6); thing('brolly',Q,1.,(9000,3000,900))
him(); dad(); left()
def astc(im):
    r=bytearray(); x=im; ctx=ae.ASTCContext(ae.ASTCConfig(ae.ASTCProfile.LDR,6,6,1,85.)); sw=ae.ASTCSwizzle.from_str('RGBA')
    while True:
        h,w=x.shape[:2]; r+=ctx.compress(ae.ASTCImage(ae.ASTCType.U8,w,h,1,np.ascontiguousarray(x).tobytes()),sw)
        if w==1: return bytes(r)
        x=cv2.resize(x,(w//2,h//2),interpolation=cv2.INTER_AREA)
def webp(im,q): f=io.BytesIO(); Image.fromarray(im,'RGBA').save(f,'WEBP',quality=q,method=6,exact=True,alpha_quality=88); return f.getvalue()
b=lambda x:base64.b64encode(x).decode(); A={}; W={}
for l in range(4):
    c=SHEET[l]; g=np.dstack([np.sqrt(np.clip(c[...,:3],0,1)),c[...,3]]); c8=(g*255).clip(1,255).round().astype(np.uint8); n8=(NORM[l]*255).clip(1,255).round().astype(np.uint8); cv2.imwrite(f'/tmp/alive{l}.png',cv2.cvtColor(c8[...,:3],cv2.COLOR_RGB2BGR))
    for k,im,q in (('mon',c8,84),('mon2',n8,86)): A[f'{k}/{l}']=b(astc(im)); W[f'{k}/{l}']=b(webp(im,q))
json.dump(A,open(REPO+'x/m6.json','w')); json.dump(W,open(REPO+'x/tm6.json','w')); json.dump(dict(figs=FIG,data=b(bytes(B)),tex=dict(a='x/m6.json',p='x/tm6.json',l=4)),open(REPO+'d/then.json','w'),separators=(',',':')); print('KB',os.path.getsize(REPO+'d/then.json')//1024,os.path.getsize(REPO+'x/m6.json')//1024,os.path.getsize(REPO+'x/tm6.json')//1024)
