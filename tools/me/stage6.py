# the light figure, its bones and its picture -> files for the game
import pickle,json,base64,numpy as np,cv2,io,ctypes as C_,meshoptimizer as mo,astc_encoder as ae,sys
from PIL import Image; from scipy.spatial.transform import Rotation as Ro; import rig
R='/home/claude/b4-no-exit/m/'; S=pickle.load(open('s1.pkl','rb')); K=pickle.load(open('baked.pkl','rb')); n0=len(S['bones'])
V,N,U,J,W,F=[],[],[],[],[],[]; k=0
for p in K['PARTS']:
    w=p['Wl'][p['vm']]; w=np.c_[w,np.zeros((len(w),n0+1-w.shape[1]))] if w.shape[1]<n0+1 else w; V.append(p['P'][p['vm']]); N.append(p['ln']); U.append(p['uv']); W.append(w); F.append(p['ix']+k); k+=len(p['vm'])
V,N,U,W,F=map(np.vstack,(V,N,U,W,F)); o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w/=w.sum(1,keepdims=True); q=np.floor(w*255+.5).astype(int); q[:,0]+=255-q.sum(1); part=np.concatenate([np.full(len(p['vm']),i) for i,p in enumerate(K['PARTS'])])
at=np.c_[U*1.,N*.5,part[:,None]*4.].astype(np.float32); lods=[F]
for tgt,er in ((4600,.03),(1500,.12)):
    d=np.zeros(F.size,np.uint32); e=np.zeros(1,np.float32); c=mo.simplify_with_attributes(d,F.astype(np.uint32).ravel(),V.astype(np.float32),at,np.array([.02,.02,.01,.01,.01,.1],np.float32),index_count=C_.c_size_t(F.size),vertex_count=C_.c_size_t(len(V)),vertex_positions_stride=C_.c_size_t(12),vertex_attributes_stride=C_.c_size_t(24),attribute_count=C_.c_size_t(6),target_index_count=C_.c_size_t(tgt*3),target_error=C_.c_float(er),options=C_.c_uint(mo.SIMPLIFY_PRUNE),result_error=e); lods.append(d[:c].reshape(-1,3).astype(np.int64)); print('coarser',c//3,round(float(e[0]),4))
od=np.zeros(F.size,np.uint32); mo.optimize_vertex_cache(od,F.astype(np.uint32).ravel(),F.size,len(V)); lods[0]=od.reshape(-1,3).astype(np.int64); rm=np.full(len(V),-1); c=0; seq=[]
for f in lods:
    for v in f.ravel():
        if rm[v]<0: rm[v]=c; c+=1; seq.append(v)
seq=np.array(seq); lods=[rm[f] for f in lods]; V,N,U,o,q=V[seq],N[seq],U[seq],o[seq],q[seq]; n=c; lo=V.min(0); sp=V.max(0)-lo
vb=np.zeros((n,24),np.uint8); vb[:,0:8]=np.c_[np.round((V-lo)/sp*65535),np.zeros(n)].astype(np.uint16).view(np.uint8).reshape(n,8); vb[:,8:12]=np.round(np.clip(U,0,1)*65535).astype(np.uint16).view(np.uint8).reshape(n,4); vb[:,12:16]=np.c_[np.round(N*127),np.zeros(n)].astype(np.int8).view(np.uint8); vb[:,16:20]=o.astype(np.uint8); vb[:,20:24]=q.astype(np.uint8)
B=bytearray()
def put(a):
    while len(B)%4: B.append(0)
    p=len(B); B.extend(a.tobytes()); return p
out=dict(n=n,lo=lo.round(6).tolist(),sp=sp.round(6).tolist(),v=put(vb),l=[[put(f.astype(np.uint16)),int(f.size)] for f in lods])
# bones: his, standing where mine are
WB=[Ro.from_quat(a) for a in S['WBIND']]; X=S['XB']; par=list(S['par']); names=list(S['bones']); hand=names.index('LeftHand'); names.append('Phone'); par.append(hand); WB.append(WB[hand]); X=np.vstack([X,K['phone']])
off=[]; rest=[]; ibm=[]
for i in range(len(names)):
    p=par[i]; off.append(X[i] if p<0 else WB[p].inv().apply(X[i]-X[p])); rest.append((WB[i] if p<0 else WB[p].inv()*WB[i]).as_quat()); M=np.eye(4); M[:3,:3]=WB[i].as_matrix(); M[:3,3]=X[i]; ibm.append(np.linalg.inv(M)[:3].ravel())
eye=np.mean([S['V'][np.unique(S['G'][g][0])].mean(0) for g in('helper-l-eye','helper-r-eye')],0)+[.012,0,0]
out|=dict(bones=names,par=par,nb=n0,off=np.array(off).round(6).ravel().tolist(),rest=np.array(rest).round(6).ravel().tolist(),ibm=np.array(ibm).round(6).ravel().tolist(),eye=(eye-X[names.index('Head')]).round(5).tolist())
wl=WB[hand].inv(); wr=WB[names.index('RightHand')].inv(); T=[p for p in pickle.load(open('parts.pkl','rb'))['PARTS'] if p['name']=='torch'][0]; out['torchL']=wr.apply(T['ax']).round(5).tolist(); out['lensL']=wr.apply(K['LENS']-X[names.index('RightHand')]).round(5).tolist()
fin=S['X']['finger3-1.L']-S['X']['wrist.L']; fin/=np.linalg.norm(fin); side=S['X']['finger2-1.L']-S['X']['finger5-1.L']; side/=np.linalg.norm(side); palm=np.cross(side,fin); tip=S['X']['finger3-3.L']-S['X']['finger3-1.L']; palm=palm if palm@tip>0 else -palm; out['palmL']=wl.apply(palm).round(5).tolist(); out['fingerL']=wl.apply(fin).round(5).tolist()
fr=S['X']['finger3-1.R']-S['X']['wrist.R']; out['fingerR']=wr.apply(fr/np.linalg.norm(fr)).round(5).tolist()
# his way of standing, walking and running; hips as high as mine
HIP=X[0][1]/rig.OFF[0][1]; out['clips']={}; print('hips',X[0],'his',rig.OFF[0],'factor',round(HIP,3))
for k_,step in (('look',2),('walk',1),('patrol',1),('run',1)):
    Rq,Tq,ci=rig.clip(k_); Rq,Tq=Rq[::step],Tq[::step]*HIP; Tq=Tq.copy(); Tq[:,1]+=X[0][1]-Tq[:,1].max() if k_=='look' else 0
    out['clips'][k_]=dict(o=put(np.round(Rq*32767).astype(np.int16)),p=put(Tq.astype(np.float32)),f=len(Rq),d=ci['d'],s=ci.get('s',0),loop=ci['loop'])
def b64(b): return base64.b64encode(bytes(b)).decode()
json.dump(dict(figs=dict(me=out),data=b64(B),tex=dict(a='x/m3.json',p='x/tm3.json')),open(R+'d/me.json','w'),separators=(',',':'))
# ---------- pictures
def astc(im,q=98.):
    r=bytearray(); x=im
    cfg=ae.ASTCConfig(ae.ASTCProfile.LDR,6,6,1,q); ctx=ae.ASTCContext(cfg); sw=ae.ASTCSwizzle.from_str('RGBA')
    while True:
        h,w=x.shape[:2]; r+=ctx.compress(ae.ASTCImage(ae.ASTCType.U8,w,h,1,x.tobytes()),sw)
        if w==1: break
        x=cv2.resize(x,(w//2,h//2),interpolation=cv2.INTER_AREA)
    return r
def webp(im,q): f=io.BytesIO(); Image.fromarray(im,'RGBA').save(f,'WEBP',quality=q,method=6,exact=True,alpha_quality=88); return f.getvalue()
A,Bm=K['A'],K['B']; a1,a2=astc(np.ascontiguousarray(A)),astc(np.ascontiguousarray(Bm)); json.dump({'mon/10':b64(a1),'mon2/10':b64(a2)},open(R+'x/m3.json','w')); json.dump({'mon/10':b64(webp(A,88)),'mon2/10':b64(webp(Bm,90))},open(R+'x/tm3.json','w'))
import os; print('points',n,'faces',[len(f) for f in lods],{f:os.path.getsize(R+f)//1024 for f in('d/me.json','x/m3.json','x/tm3.json')},'astc bytes',len(a1))
