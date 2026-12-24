# the head: fewer triangles, its own picture sheet, and how loose every place of a snake is -> m/d/gorgon.json
import sys,json,base64,io,pickle,time; sys.path.insert(0,'/home/claude/work/mon'); import boxer1,glb,make,view; from make import *; import ctypes as C_; from PIL import Image
REPO='/home/claude/b4-no-exit/m/d/gorgon.json'; K=.38; N_=38000; RES=2048
g=glb.read(D+'glb/medusa_rig.glb'); V,I=g['V'],weld(g['V'],g['I']); f_low=D+'bk/medusa_low.pkl'
if not os.path.exists(f_low):
    h=seen(V,I); I2=I[spread(I,len(V),h>=2,2)]; c=np.array([.12,.44,0]); w=1-np.clip((np.linalg.norm((V-c)/np.array([.20,.30,.19]),axis=1)-.9)/.35,0,1); w*=V[:,0]>.02; P=V+(V-c)*(.55*w)[:,None]
    L,F=decimate(P,I2,N_); tr,bc,d=nearest(P,I2,L); v=np.einsum('nk,nkj->nj',bc,V[I2[tr]]); pw=np.einsum('nk,nkj->nj',bc,P[I2[tr]]); hn=nz(np.einsum('nk,nkj->nj',bc,g['N'][I2[tr]])); vm,ix,uv,info=unwrap(pw,F,RES); print('low',len(F),info); uv=uv/max(uv.max(),1.) if uv.max()>1.001 else uv
    pickle.dump(dict(V=v,N=hn,F=F,parts=[(vm,ix,uv,0)]),open(f_low,'wb'))
r=pickle.load(open(f_low,'rb'))
if not os.path.exists(D+'bk/medusa_bake.pkl'): make.low=lambda m:r; make.bake('medusa',res=RES,ss=1,rays=36)
p=pickle.load(open(D+'bk/medusa_bake.pkl','rb'))[0]; vm,ix,uv,_=r['parts'][0]; v,n=r['V'][vm],r['N'][vm]
b=v[v[:,1]<.05]; o=np.array([b[:,0].mean(),0,b[:,2].mean()]); print('neck',o.round(3),'wide',np.ptp(b,0).round(3))
d=np.linalg.norm((v-np.array([-.02,.47,0]))/np.array([.21,.34,.175]),axis=1); t=np.clip((d-1.15)/1.05,0,1); w=t*t*(3-2*t)*np.clip((v[:,1]-.05)/.1,0,1)
eyes=[]
for z in(.0945,-.103): 
    k=np.where((np.abs(v[:,2]-z)<.014)&(np.abs(v[:,1]-.437)<.014)&(v[:,0]>0))[0]; e=v[k[np.argmax(v[k,0])]]; eyes.append(((np.array([e[0],.437,z])-o)*K).round(5).tolist())
# order for the chip
od=np.zeros(ix.size,np.uint32); mo.optimize_vertex_cache(od,ix.astype(np.uint32).ravel(),ix.size,len(v)); F0=od.reshape(-1,3).astype(np.int64); rm=np.full(len(v),-1); q=0; seq=[]
for x in F0.ravel():
    if rm[x]<0: rm[x]=q; q+=1; seq.append(x)
F0=rm[F0]; v=(v[seq]-o)*K; n=n[seq]; u=uv[seq]; w=w[seq]; lo=v.min(0); sp=v.max(0)-lo; vb=np.zeros((q,16),np.uint8); vb[:,0:8]=np.c_[np.round((v-lo)/sp*65535),np.round(w*65535)].astype(np.uint16).view(np.uint8).reshape(q,8); vb[:,8:12]=np.round(np.clip(u,0,1)*65535).astype(np.uint16).view(np.uint8).reshape(q,4); vb[:,12:16]=np.c_[np.round(n*127),np.zeros(q)].astype(np.int8).view(np.uint8)
def webp(im,ql): f=io.BytesIO(); Image.fromarray(im,'RGBA').save(f,'WEBP',quality=ql,method=6,exact=True,alpha_quality=55); return base64.b64encode(f.getvalue()).decode()
c=p['col'].clip(0,255); lin=(c/255.)**2.2; g_=np.sqrt(lin*.92)*255; a=cv2.GaussianBlur(np.clip(p['ao'],0,1).astype(np.float32),(0,0),1.6); A=np.dstack([g_[...,::-1],a*255]).clip(1,255).round().astype(np.uint8); x=p['nor']; ro=np.clip(p['orm'][...,1]/255.,.18,.95); B=np.dstack([x[...,0]*127.5+127.5,x[...,1]*127.5+127.5,ro*255,np.full(ro.shape,255)]).clip(1,255).round().astype(np.uint8)
j=dict(lo=lo.round(6).tolist(),sp=sp.round(6).tolist(),px=RES,grip=.055,eyes=eyes,lod=[[0,int(F0.size)]],v=base64.b64encode(vb.tobytes()).decode(),i=base64.b64encode(F0.astype(np.uint16).tobytes()).decode(),a=webp(A,70),n=webp(B,80)); json.dump(j,open(REPO,'w'),separators=(',',':')); print('points',q,'faces',len(F0),'size',v.min(0).round(3),v.max(0).round(3),'eyes',eyes,'KB',os.path.getsize(REPO)//1024,'a',len(j['a'])//1024,'n',len(j['n'])//1024,'rough',ro.mean().round(2))
