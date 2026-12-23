from see import *; import pickle,ctypes,time,os,sys
from scipy.spatial import cKDTree; import scipy.sparse as sp
from lib2 import sdf,nb,tri,normals
from scipy.spatial.transform import Rotation as Ro
S=pickle.load(open('s1.pkl','rb')); Q=pickle.load(open('hood0.pkl','rb')); V,VP,G=S['V'],S['VP'],S['G']; v,t,ue=Q['v'],Q['t'],Q['ue']; n=len(v); t0=time.time()
# every point of the cloth moves with the skin beneath it
B=list(S['WB']); WB=np.stack([S['WB'][b] for b in B],1); use=np.unique(np.r_[G['helper-tights'][0].ravel(),G['body'][0].ravel()]); tight=np.unique(G['helper-tights'][0]); src=np.r_[tight,np.array([i for i in np.unique(G['body'][0]) if V[i,1]>Q['eye'][1]-.13])]; d,i=cKDTree(V[src]).query(v,k=10,workers=2); w=1/(d+.01)**2; w/=w.sum(1,keepdims=True); W=np.einsum('nk,nkb->nb',w,WB[src][i])
NB=nb(t,n); deg=np.asarray(NB.sum(1)).ravel()
for _ in range(14): W=W*.5+(NB@W)/deg[:,None]*.5
P=np.zeros_like(v); 
for k,b in enumerate(B):
    if W[:,k].max()>1e-4: P+=W[:,k:k+1]*(Ro.from_quat(S['RT'][b]).apply(v-S['HD'][b])+S['X'][b])
# how long the cloth itself is: more of it than the body needs
m=v.copy(); HEM=Q['HEM']; ysh=S['HD']['upperarm01.L'][1]; arms=[k for k,b in enumerate(B) if b.startswith(('upperarm','lowerarm','wrist','meta','finger','shoulder01'))]; aw=W[:,arms].sum(1); hw=W[:,[k for k,b in enumerate(B) if b in('head','neck03','jaw') or b.startswith(('oris','levator','temporal','orbic','special','risorius'))]].sum(1)
ss=lambda a,b,x: (lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); tor=(1-ss(.35,.65,aw))*(1-hw)
CUFF=.058; RIB=.062; cx=lambda y: np.interp(y,[.85,1.0,1.2,1.4],[.0,.0,.0,.0]); tag=np.zeros(n); mat=np.zeros((n,3)); 
o0=v[(np.abs(v[:,1]-HEM)<.05)]; ox=(o0[:,0].min()+o0[:,0].max())/2
b_=ss(HEM+RIB+.012,HEM+RIB-.006,v[:,1])*(tor>.5); r=np.c_[v[:,0]-ox,v[:,2]]; f=1-.17*b_; m[:,0]=ox+r[:,0]*f; m[:,2]=r[:,1]*f; tag=np.where(b_>.5,2,tag)
m[:,1]-=tor*np.clip(ysh-.05-v[:,1],0,None)*.075
S_=np.zeros(n); 
for s,sg in (('L',-1),('R',1)):
    a,b,c=Q['ARM'][s]; e1,e2=nz(b-a),nz(c-b); L1,L2=np.linalg.norm(b-a),np.linalg.norm(c-b); on=(v[:,2]*sg>0)&(aw>.3); s1=np.clip((v-a)@e1,-.02,L1); s2=np.clip((v-b)@e2,0,None); al=np.where((v-b)@e2>0,L1+s2,s1); wgt=ss(.3,.8,aw)*on; end=L1+L2+.012-al; 
    e=np.where(((v-b)@e2>0)[:,None],e2,e1); m+=e*(wgt*np.clip(al-.10,0,None)*.115)[:,None]
    q=ss(CUFF+.010,CUFF-.006,end)*on*(aw>.6); ax=b+e2*((v-b)@e2)[:,None]; m-= (v-ax)*(q*.40)[:,None]; tag=np.where(q>.5,1,tag); S_=np.where(on,al,S_)
R=np.linalg.norm(m[ue[:,0]]-m[ue[:,1]],axis=1)
# across every edge: the two points opposite of it resist folding
ek={}; op=[]
for a,b,c in t:
    for i,j,k in ((a,b,c),(b,c,a),(c,a,b)):
        q=(i,j) if i<j else (j,i)
        if q in ek: op.append((ek[q],k))
        else: ek[q]=k
op=np.array(op); RO=np.linalg.norm(m[op[:,0]]-m[op[:,1]],axis=1)
# and points further apart, so that folds stay as wide as thick cloth makes them
N2=(NB@NB); N3=(N2@NB).tocoo(); far=N3.row<N3.col; r3=N3.row[far]; c3=N3.col[far]; dd=np.linalg.norm(m[r3]-m[c3],axis=1); k=(dd>.017)&(np.random.default_rng(2).random(len(dd))<.10); r3,c3,dd=r3[k],c3[k],dd[k]; print('pairs',len(ue),len(op),len(dd))
rib=(tag[ue[:,0]]>0)&(tag[ue[:,1]]>0); dt2=(1/60/40)**2
E=np.r_[ue,op,np.c_[r3,c3]].astype(np.int32); RL=np.r_[R,RO,dd].astype(np.float32); C=np.r_[np.where(rib,.0,.004),np.full(len(op),6.),np.full(len(dd),30.)]*dt2; C=C.astype(np.float32); o=np.random.default_rng(3).permutation(len(E)); E,RL,C=E[o].copy(),RL[o].copy(),C[o].copy()
if os.path.exists('sdfp.pkl'): D,ax=pickle.load(open('sdfp.pkl','rb'))
else: D,ax=sdf(VP,tri(*G['body'])[0],np.array([-.26,.70,-.40]),np.array([.30,1.84,.40]),.0065); pickle.dump((D,ax),open('sdfp.pkl','wb'))
print('field',D.shape,round(time.time()-t0,1)); from scipy.ndimage import gaussian_filter; D=gaussian_filter(D,.6)
thick=np.where(aw>.5,.0065,.011).astype(np.float32); thick=np.where(hw>.5,.012,thick).astype(np.float32); thick[tag==1]=.004
pin=np.zeros(n,np.float32); want=P.astype(np.float32).copy()
for s,sg in (('L',-1),('R',1)): a,b,c=Q['ARM'][s]; e2=nz(c-b); end=np.linalg.norm(c-b)+.012-(v-b)@e2; on=(v[:,2]*sg>0)&(aw>.6)&(end<.02); pin[on]=.02
L=ctypes.CDLL('./cloth.so'); p=np.ascontiguousarray(P.astype(np.float32)); D4=np.ascontiguousarray(D.astype(np.float32)); fp=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
def go(frames,sub,grav,mu,damp,push): L.run(fp(p),n,E.ctypes.data_as(ctypes.POINTER(ctypes.c_int)),fp(RL),fp(C),len(E),fp(want),fp(pin),fp(thick),fp(D4),*[ctypes.c_int(k) for k in D.shape],*[ctypes.c_float(float(a[0])) for a in ax],ctypes.c_float(.0065),frames,sub,ctypes.c_float(grav),ctypes.c_float(mu),ctypes.c_float(damp),ctypes.c_float(push))
go(14,40,0.,.0,.93,.0006); go(70,40,9.8,.35,.9985,.002); go(30,40,9.8,.6,.985,.002); print('fallen',round(time.time()-t0,1),p.min(0),p.max(0))
pickle.dump(dict(p=p.astype(float),t=t,m=m,v=v,W=W,B=B,tag=tag,aw=aw,hw=hw,S=S_,rim=Q['rim'],tor=tor),open('hood1.pkl','wb'))
F=tri(*G['body'])[0]; us,inv=np.unique(F,return_inverse=True); M=[(p.astype(float),t,np.zeros((n,2)),(120,120,125),None),(VP[us],inv.reshape(-1,3),np.zeros((len(us),2)),(140,170,210),None)]; c=np.array([0,1.25,0]); I_=shots(M,[((3.2,1.3,0),c,24),((2.2,1.4,2.2),c,24),((-3.2,1.3,0),c,24),((1.3,1.62,.35),(0,1.55,0),24)],w=460,h=700); cv2.imwrite('../out/me4.jpg',np.hstack(I_))
