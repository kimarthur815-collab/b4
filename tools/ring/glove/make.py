# mesh and pictures of the glove -> m/d/glove.json
import ctypes as C,numpy as np,cv2,time,sys,json,base64,io
from PIL import Image,ImageDraw,ImageFont
lib=C.CDLL('./glove.so'); f=lambda a:a.ctypes.data_as(C.c_void_p); t0=time.time(); CUFF,IN,UP,CY=-.092,.07,.72,.112
wy=lambda y:IN+(UP-IN)*(y-CUFF)/(CY-CUFF)
def mesh(k,nu,ws):
    ws=np.array(ws,np.float32); n=(nu+1)*len(ws); P=np.zeros((n,3),np.float32); N=np.zeros((n,3),np.float32); lib.mesh(k,nu,len(ws)-1,f(ws),f(P),f(N)); u=np.tile(np.arange(nu+1)/nu,len(ws)); w=np.repeat(ws,nu+1); I=[]
    for j in range(len(ws)-1):
        for i in range(nu):
            a=j*(nu+1)+i; I+= [a,a+1,a+nu+2,a,a+nu+2,a+nu+1]
    return P,N,u,w,np.array(I)
def rows(fine):
    a=[0,.045,IN-2e-4,IN+2e-4]+[wy(y) for y in ([-.0905,-.0878,-.0845,-.074,-.064,-.0573,-.0548,-.045,-.032,-.019,-.0092,-.0067,.004,.014,.024,.035,.047,.060,.073,.086,.099] if fine else [-.0878,-.070,-.0573,-.0548,-.032,-.0092,-.0067,.014,.040,.070,.095])]
    return a+list(np.linspace(UP,1,15 if fine else 7))
def tw(fine): return list(np.linspace(0,.70,11 if fine else 5))[:-1]+list(np.linspace(.70,1,7 if fine else 4))
S=1024; H1=768; TW,TH=512,256; PAD=3
out={'v':[], 'i':[], 'lod':[]}; base=0; off=0
for fine in (1,0):
    st=off
    for k,nu,ws in [(0,56 if fine else 24,rows(fine)),(1,20 if fine else 10,tw(fine))]:
        P,N,u,w,I=mesh(k,nu,ws)
        U=u if k==0 else (PAD+u*(TW-2*PAD))/S; W=(w*H1/S*.9985+.0004) if k==0 else (H1+w*TH*.996+.5)/S
        # outside is where the normal points to
        T=P[I.reshape(-1,3)]; g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); s=(g*N[I.reshape(-1,3)].sum(1)).sum(1); I=I.reshape(-1,3); I[s<0]=I[s<0][:,::-1]; keep=np.linalg.norm(g,axis=1)>1e-10; I=I[keep]
        out['v'].append(np.concatenate([P,N,U[:,None],W[:,None]],1)); out['i'].append(I.reshape(-1)+base); base+=len(P); off+=I.size
    out['lod'].append([st,off-st])
Vv=np.concatenate(out['v']); Ii=np.concatenate(out['i']); print('points',len(Vv),'triangles',[l[1]//3 for l in out['lod']],round(time.time()-t0,1))
# ---- pictures
def bake(k,w,h,pad,ao): P=np.zeros((h*w,3),np.float32); N=np.zeros((h*w,3),np.float32); A=np.zeros(h*w,np.float32); W=np.zeros(h*w,np.float32); M=np.zeros(h*w,np.uint8); lib.bake(k,w,h,pad,f(P),f(N),f(A),f(W),f(M),ao); return P.reshape(h,w,3),N.reshape(h,w,3),A.reshape(h,w),W.reshape(h,w),M.reshape(h,w)
nrm=np.zeros((S,S,4),np.float32); nrm[...,:2]=.5; nrm[...,2:]=1; alb=np.zeros((S,S,4),np.float32); alb[...,3]=1; alb[...,:3]=.9
un=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def low(k,w,h,pad):
    # the normal the coarse mesh has at every texel, and where the picture's two axes point on it
    nu,ws=(56,rows(1)) if k==0 else (20,tw(1)); P,N,_,_,_=mesh(k,nu,ws); P=P.reshape(len(ws),nu+1,3); N=N.reshape(len(ws),nu+1,3); u=((np.arange(w)+.5-pad)/(w-2*pad))%1*nu; v=(np.arange(h)+.5)/h; j=np.clip(np.searchsorted(ws,v,side='right')-1,0,len(ws)-2); fv=(v-np.array(ws)[j])/(np.array(ws)[j+1]-np.array(ws)[j]); i=np.minimum(u.astype(int),nu-1); fu=u-i
    J,I2=np.meshgrid(j,i,indexing='ij'); FV,FU=np.meshgrid(fv,fu,indexing='ij'); FV=FV[...,None]; FU=FU[...,None]; g=lambda A:(A[J,I2]*(1-FU)+A[J,I2+1]*FU)*(1-FV)+(A[J+1,I2]*(1-FU)+A[J+1,I2+1]*FU)*FV
    n=un(g(N)); du=(P[J,I2+1]-P[J,I2])*(1-FV)+(P[J+1,I2+1]-P[J+1,I2])*FV; dv=(P[J+1,I2]-P[J,I2])*(1-FU)+(P[J+1,I2+1]-P[J,I2+1])*FU; du*=nu; dv/=(np.array(ws)[j+1]-np.array(ws)[j])[:,None,None]; return n,du,dv
for k,w,h,pad,x0,y0 in [(0,S,H1,0,0,0),(1,TW,TH,PAD,0,H1)]:
    P,N,_,W,M=bake(k,w,h,pad,0); _,_,A,_,_=bake(k,w//4,h//4,pad//4,1); A=cv2.resize(cv2.GaussianBlur(A,(3,3),.7),(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)
    n,du,dv=low(k,w,h,pad); 
    # the same axes the shader makes for itself: across v and across u
    vsgn=np.sign((np.cross(du,dv)*n).sum(-1,keepdims=True)); T=np.cross(dv,n)*vsgn; B=np.cross(n,du)*vsgn; sc=np.sqrt(np.maximum((T*T).sum(-1),(B*B).sum(-1)))[...,None]; T/=sc; B/=sc
    # per unit of the whole picture, not of the chart
    d=N-n*(N*n).sum(-1,keepdims=True); d=d/np.maximum(1,np.linalg.norm(d,axis=-1,keepdims=True)/.95); a=(T*T).sum(-1); b=(T*B).sum(-1); c=(B*B).sum(-1); p=(d*T).sum(-1); q=(d*B).sum(-1); D=np.maximum(a*c-b*b,1e-6); x=(p*c-q*b)/D; y=(q*a-p*b)/D; r=np.maximum(1,np.hypot(x,y)/.97); x/=r; y/=r
    rough=np.where(M==1,.80,np.where(M==2,.55,np.where(M==3,.95,.36)))+.0; rough=rough+np.where(M==0,.26*np.clip(W,0,1)+.10*(1-A),0)
    R=nrm[y0:y0+h,x0:x0+w]; R[...,0]=x*.5+.5; R[...,1]=y*.5+.5; R[...,2]=A; R[...,3]=np.clip(rough,0,1)
    nz=cv2.GaussianBlur(np.random.default_rng(4+k).normal(size=(h,w)).astype(np.float32),(0,0),9); nz/=nz.std(); col=np.ones((h,w,3),np.float32)*(.97+.03*nz[...,None]); col=np.clip(col,.8,1.05); sc_=np.clip(W,0,1)[...,None]
    alb_=R*0; leather=col*(1-.12*(1-A[...,None]))*(1-.10*sc_); alb_[...,:3]=np.where((M==1)[...,None],.86*col*(.93+.07*A[...,None])*np.array([1,.985,.95]),np.where((M==2)[...,None],.18,np.where((M==3)[...,None],.16,leather))); alb_[...,3]=np.where(M==0,1-.07*sc_[...,0],0); alb[y0:y0+h,x0:x0+w]=alb_
    print('part',k,round(time.time()-t0,1),'normal',np.abs(x).mean().round(3),np.abs(y).mean().round(3),'ao',A.mean().round(3))
# what is written on it, in the corner that is left: the maker's name, and the number of the floor
def text(t,w,h,font,sz): im=Image.new('L',(w*4,h*4),0); d=ImageDraw.Draw(im); fo=ImageFont.truetype(font,sz*4); b=d.textbbox((0,0),t,font=fo); d.text(((w*4-(b[2]-b[0]))/2-b[0],(h*4-(b[3]-b[1]))/2-b[1]),t,font=fo,fill=255); return np.asarray(im.resize((w,h),Image.LANCZOS)).astype(np.float32)/255
def worn(m,s,k): g=np.random.default_rng(s).normal(size=m.shape).astype(np.float32); a=cv2.GaussianBlur(g,(0,0),3); a/=a.std(); b=cv2.GaussianBlur(g[::-1],(0,0),12); b/=b.std(); return m*np.clip(1.25-(np.clip(a+b*.9-k,0,1)*2.2),0,1)
ink=np.zeros((256,512),np.float32); ink[4:140,4:508]=worn(text('한풀이',504,136,'/home/claude/box/fonts/bhs.ttf',128),5,1.05); ink[148:252,4:200]=worn(text('B4',196,104,'/home/claude/work/fonts/over800.ttf',108),6,1.3); c=alb[H1:,TW:]; c[...,:3]=ink[...,None]; c[...,3]=0
q=lambda a:np.round(np.clip(a,0,1)*255).astype(np.uint8); cv2.imwrite('n.png',q(nrm)[...,[2,1,0,3]]); cv2.imwrite('a.png',q(alb)[...,[2,1,0,3]])
def webp(a,qu,aq): b=io.BytesIO(); Image.fromarray(a,'RGBA').save(b,'WEBP',quality=qu,alpha_quality=aq,method=6,exact=True); return b.getvalue()
A_=webp(q(alb),84,80); 
# the finer the grain, the more it costs: colours of a normal picture are not colours, so nothing is thrown away between its channels
N1=io.BytesIO(); Image.fromarray(np.dstack([q(nrm)[...,0]]*3)).save(N1,'WEBP',quality=88,method=6); N2=io.BytesIO(); Image.fromarray(np.dstack([q(nrm)[...,1]]*3)).save(N2,'WEBP',quality=88,method=6); N3=io.BytesIO(); Image.fromarray(np.dstack([cv2.resize(q(nrm)[...,2],(512,512),interpolation=cv2.INTER_AREA),cv2.resize(q(nrm)[...,3],(512,512),interpolation=cv2.INTER_AREA),np.zeros((512,512),np.uint8)])).save(N3,'WEBP',quality=90,method=6)
b64=lambda b:base64.b64encode(b).decode(); vb=np.zeros((len(Vv),12),np.int16); LO=Vv[:,:3].min(0); SP=Vv[:,:3].max(0)-LO; buf=np.zeros(len(Vv),dtype=[('p','<u2',4),('u','<u2',2),('n','i1',4)]); buf['p'][:,:3]=np.round((Vv[:,:3]-LO)/SP*65535); buf['u']=np.round(np.clip(Vv[:,6:8],0,1)*65535); buf['n'][:,:3]=np.round(Vv[:,3:6]*127)
print('colour',len(A_)//1024,'normal',len(N1.getvalue())//1024,len(N2.getvalue())//1024,len(N3.getvalue())//1024,'shape',buf.nbytes//1024,Ii.size*2//1024,'KB',round(time.time()-t0,1))
json.dump({'n':len(Vv),'lo':[round(float(x),6) for x in LO],'sp':[round(float(x),6) for x in SP],'lod':out['lod'],'v':b64(buf.tobytes()),'i':b64(Ii.astype('<u2').tobytes()),'a':b64(A_),'nx':b64(N1.getvalue()),'ny':b64(N2.getvalue()),'ar':b64(N3.getvalue())},open(sys.argv[1],'w'))
