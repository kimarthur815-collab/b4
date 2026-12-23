# the sheet falls over the kneeling one, breathes with it, rises, walks, drops, reaches
import sys; sys.path.insert(0,'/home/claude/work/mon'); from make import *; import anim,ctypes as C,view
S=1.85; FPS=60; CD=D+'cloth/'
def axis(neg,pos,f0,f1,fine=.0118,grow=1.12,big=.064):
    # places along one side of the sheet: close together over the face, further apart towards the hem
    mid=np.arange(f0,f1+fine/2,fine); r=[mid[-1]]; s=fine
    while r[-1]<pos: s=min(s*grow,big); r.append(r[-1]+s)
    l=[mid[0]]; s=fine
    while l[-1]>-neg: s=min(s*grow,big); l.append(l[-1]-s)
    return np.array(l[:0:-1]+mid.tolist()+r[1:])
X=axis(1.88,1.60,-.10,.47); Z=axis(1.62,1.62,-.24,.24); nx,nz_=len(X),len(Z); print('sheet',nx,'x',nz_,nx*nz_); gx,gz=np.meshgrid(X,Z,indexing='ij'); n=nx*nz_; id_=np.arange(n).reshape(nx,nz_)
ax=np.gradient(X)[:,None]*np.gradient(Z)[None]; mass=ax.ravel()*.32; w=(1/np.maximum(mass,1e-5)).astype(np.float32); w=np.minimum(w,2.2e4)
ca,cb,cl,ck=[],[],[],[]
def link(a,b,k): a=a.ravel(); b=b.ravel(); ca.append(a); cb.append(b); cl.append(np.hypot(gx.ravel()[a]-gx.ravel()[b],gz.ravel()[a]-gz.ravel()[b])); ck.append(np.full(len(a),k))
link(id_[:-1],id_[1:],0); link(id_[:,:-1],id_[:,1:],0); link(id_[:-1,:-1],id_[1:,1:],25); link(id_[1:,:-1],id_[:-1,1:],25); link(id_[:-2],id_[2:],260); link(id_[:,:-2],id_[:,2:],260)
stick=np.exp(-((gx.ravel()-.02)**2+gz.ravel()**2)/.075**2)
ca,cb,cl,ck=map(np.concatenate,(ca,cb,cl,ck)); o=np.random.default_rng(1).permutation(len(ca)); ca,cb,cl,ck=ca[o],cb[o],cl[o],ck[o]
# bending and long links only push apart: a sheet folds freely but does not crumple to nothing
H=np.load(CD+'head.npz'); L=C.CDLL(CD+'sim.so'); fp=lambda a: np.ascontiguousarray(a,np.float32).ctypes.data_as(C.c_void_p); ip=lambda a: np.ascontiguousarray(a,np.int32).ctypes.data_as(C.c_void_p)
sys.path.insert(0,D); from paint import noise
q=np.stack([gx.ravel(),gz.ravel()*1.,gx.ravel()*0],1); floor=.004+.030*np.clip(noise(q+9,2.6,3,3)-.38,0,1)
# ---------- the body ----------
g=glb.read(D+'glb/crawler_rig.glb'); nm=g['names']; ix={k:i for i,k in enumerate(nm)}
def clip(k): return anim.clip(f'{D}clip/{k}.glb')
sit,stalk,arms=clip('crawler_cover1'),clip('crawler_stalk1'),clip('crawler_cover2')
def sl(a,b,t): b=np.where(np.sum(a*b,-1,keepdims=True)<0,-b,b); r=a*(1-t)+b*t; return r/np.linalg.norm(r,axis=-1,keepdims=True)
def at(c,f): f=min(max(f,0),len(c['t'])-1.001); i=int(f); t=f-i; R=sl(c['R'][i],c['R'][i+1],t); P=c['P'][i]*(1-t)+c['P'][i+1]*t; P=P.copy(); P[0,0]=0; P[0,2]=0; return R,P
def mixp(a,b,t): return sl(a[0],b[0],t),a[1]*(1-t)+b[1]*t
def turned(R,P,par,pitch,yaw=0,lean=0):
    W=anim.fk(R,P,par); return W
def body(R,P,puff=0.,face=0.,nod=0.,lift=0.,hand=1.):
    # bones -> tubes and the head's place; face 1: the head looks straight ahead
    W=anim.fk(R,P,sit['par']); p={k:W[ix[k]][:3,3]*S for k in ix}; h=W[ix['Head']].copy(); ref=g['world'][ix['Head']]
    # head frame: rest axes turned by the bone
    Rm=h[:3,:3]@np.linalg.inv(ref[:3,:3]); f=Rm[:,0]; tgt=nz(np.array([1.,-.16+nod,0])); F=nz(f*(1-face)+tgt*face); up=np.array([0,1.,0]); sd=nz(np.cross(F,up)); u=np.cross(sd,F); HR=np.stack([F,u,sd],1); hp=p['Head']+np.array([.01,.0,0]); M=np.c_[HR,hp].astype(np.float32).ravel()
    c=[]; add=lambda a,ra,b,rb: c.append([*a,ra,*b,rb]); mid=lambda a,b,t: a*(1-t)+b*t
    for s in('Left','Right'):
        add(p[s+'Arm'],.058,p[s+'ForeArm'],.046); add(p[s+'ForeArm'],.045,p[s+'Hand'],.034); add(p[s+'Hand'],.044*hand,p[s+'HandMiddle1'],.054*hand); add(p[s+'HandMiddle1'],.054*hand,mid(p[s+'HandMiddle1'],p[s+'HandMiddle3'],1.2),.040*hand); add(p[s+'HandThumb1'],.030*hand,p[s+'HandThumb3'],.026*hand)
        add(p[s+'UpLeg'],.080,p[s+'Leg'],.058); add(p[s+'Leg'],.056,p[s+'Foot'],.042); add(p[s+'Foot'],.045,p[s+'ToeBase'],.040); add(p['Spine2']+[0,.02,0],.085*(1+puff),p[s+'Arm'],.062)
    k=1+puff; add(p['Hips'],.115,p['Spine'],.110); add(p['Spine'],.108*k,p['Spine1'],.112*k); add(p['Spine1'],.115*k,p['Spine2'],.118*k); sd2=np.array([0,0,.062]); add(p['Spine1']+sd2,.098*k,p['Spine2']+sd2,.100*k); add(p['Spine1']-sd2,.098*k,p['Spine2']-sd2,.100*k); add(p['Spine2'],.09,p['Neck'],.060); add(p['Neck'],.055,p['Head'],.052)
    return np.array(c,np.float32),M
CYC=(54,115)
def walk_pose(ph): i,j=CYC; f=i+(ph%1)*(j-i); a=at(stalk,f); k=(ph%1)*(j-i); 
def wpose(ph):
    i,j=CYC; m=j-i; k=(ph%1)*m; a=at(stalk,i+k); 
    if k>m-10: t=(k-(m-10))/10; a=mixp(a,at(stalk,max(i+k-m,0)),t*.98)
    return a
WC=1.25 # seconds for two steps
ez=lambda t: t*t*(3-2*t)
def crown():
    # the sheet is held at the top of the head: where its middle touches the skull
    sd=H['sd'].reshape(H['n']); lo,h=H['lo'],float(H['h']); idx=[]; loc=[]; top=None
    ys=np.arange(sd.shape[1])*h+lo[1]; hx=-.005
    for i in np.where((gx.ravel()>-.055)&(gx.ravel()<.075)&(np.abs(gz.ravel())<.055))[0]:
        x,z=gx.ravel()[i]+hx,gz.ravel()[i]; a,b=int(round((x-lo[0])/h)),int(round((z-lo[2])/h)); col=sd[a,:,b]; k=np.where(col<.004)[0]
        if len(k): idx.append(i); loc.append([x,ys[k.max()]+.004,z])
    return np.array(idx,np.int32),np.array(loc,np.float32)
HX=float(body(*wpose(0),face=.85)[1][3])+.015
class Sim:
    def __init__(s): p=np.stack([gx.ravel()+HX,np.full(n,1.80)+.02*noise(q+3,3.,5,2),gz.ravel()],1).astype(np.float32); L.setup(C.c_int(n),fp(p),fp(w),fp(floor),C.c_int(len(ca)),ip(ca),ip(cb),fp(cl),fp(ck),fp(H['sd']),ip(H['n']),fp(H['lo']),C.c_float(float(H['h'])),fp(stick)); s.c=None; s.pi,s.pl=crown(); print('held',len(s.pi),s.pl.min(0),s.pl.max(0)); L.pins(C.c_int(len(s.pi)),ip(s.pi),fp(s.pl),C.c_float(.5))
    def go(s,b,fv=0.,suck=0.,rng=.10,drag=.7,mu=.55,sub=18):
        c,M=b; c0,M0=s.c or (c,M); L.frame(C.c_float(1/FPS),C.c_int(sub),C.c_int(len(c)),fp(c0),fp(c),fp(M0),fp(M),C.c_float(fv),C.c_float(suck),C.c_float(rng),C.c_float(drag),C.c_float(mu),C.c_float(.006),fp(H['mouth'])); s.c=(c,M)
    def get(s): p=np.empty((n,3),np.float32); L.get(p.ctypes.data_as(C.c_void_p)); return p
    def vel(s): p=np.empty((n,3),np.float32); L.getv(p.ctypes.data_as(C.c_void_p)); return p
    def put(s,p,v): L.put(fp(p),fp(v))
if __name__=='__main__':
    print('head at',HX); t0=time.time(); s=Sim(); out={}; B=2.9; br=lambda t: np.sin(2*np.pi*t/B)
    def sitb(t): f=40+10*np.sin(2*np.pi*t/B); return body(*at(sit,f),puff=.085*br(t),face=.75,nod=.05*br(t+.3))
    air=lambda t: 26+300*max(0,br(t))**1.5-30*max(0,-br(t))
    pw=int(WC*FPS); q0=body(*wpose(0),face=.85)
    for k in range(int(2.2*FPS)): s.go(q0,drag=1.2)
    for k in range(pw*4): ph=k/FPS/WC; s.go(body(*wpose(ph),puff=.03,face=.85),fv=-1.15*min(1,k/40)*min(1,(pw*4-k)/30),suck=20)
    for k in range(int(1.0*FPS)): u=ez((k+1)/FPS); s.go(body(*mixp(wpose(0),at(sit,40),u),face=.85-.1*u),drag=1.4)
    for k in range(int(3.2*FPS)): s.go(sitb(k/FPS),suck=air(k/FPS))
    print('settled',round(time.time()-t0,1)); T=int(3.2*FPS); per=int(B*FPS); rec=[]
    for k in range(per*2): 
        s.go(sitb((T+k)/FPS),suck=air((T+k)/FPS))
        rec.append(s.get())
    out['sit']=np.array(rec); tt=(T+2*per)/FPS; print('sit',round(time.time()-t0,1)); keep=(s.get(),s.vel(),s.c); np.savez(CD+'keep.npz',p=keep[0],v=keep[1])
    a=at(sit,40+10*np.sin(2*np.pi*tt/B)); R=int(1.9*FPS); rec=[]
    for k in range(R): u=ez((k+1)/R); ph=(k-R)/FPS/WC; s.go(body(*mixp(a,wpose(ph),u),puff=.05,face=.8),fv=-1.15*max(0,u-.7)/.3,suck=26+160*u); rec.append(s.get())
    out['rise']=np.array(rec); print('rise',round(time.time()-t0,1)); rec=[]
    for k in range(pw*7):
        ph=k/FPS/WC; b=.5+.5*np.sin(2*np.pi*ph); s.go(body(*wpose(ph),puff=.03,face=.85,nod=.06*np.sin(4*np.pi*ph)),fv=-1.15,suck=110+190*b)
        if k>=pw*5: rec.append(s.get())
    if 1: b_=body(*wpose(0),face=.85)[1].reshape(3,4); v=(s.get()-b_[:,3])@b_[:,:3]; k_=np.argmin(np.linalg.norm(v-np.array([.03,.17,0]),axis=1)); f_=np.argmin(np.linalg.norm(v-H['mouth'],axis=1)); print('over the head lies',gx.ravel()[k_].round(3),gz.ravel()[k_].round(3),'over the mouth',gx.ravel()[f_].round(3),gz.ravel()[f_].round(3))
    out['walk']=np.array(rec); print('walk',round(time.time()-t0,1)); W0=(s.get(),s.vel(),s.c)
    R=int(1.5*FPS); rec=[]
    for k in range(R): u=ez(min(1,(k+1)/(.34*FPS))); s.go(body(*mixp(wpose(0),at(sit,40),u),face=.7),fv=-1.15*(1-u),suck=120*(1-u)+26*u,drag=.7+2.6*u*(k<50)); rec.append(s.get())
    out['drop']=np.array(rec); print('drop',round(time.time()-t0,1)); s.put(W0[0],W0[1]); s.c=W0[2]; R=int(.9*FPS); rec=[]
    for k in range(R): u=ez(min(1,(k+1)/(.30*FPS))); b=mixp(wpose(k/FPS/WC),at(arms,41),u); s.go(body(b[0],b[1],puff=.06,face=1.,nod=.12*u,hand=1+.45*u),fv=-1.15*(1-u),suck=180+200*u,drag=.5); rec.append(s.get())
    out['reach']=np.array(rec); np.savez(CD+'frames.npz',nx=nx,nz=nz_,X=X,Z=Z,**out); print('all',round(time.time()-t0,1),{k:v.shape for k,v in out.items()})
