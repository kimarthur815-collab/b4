# builds m/d/palm.json: a hand made hollow for shouting, in the sleeve of a padded coat
from build import *
import sys
AW,AH,HH=1024,1280,972 # the sheet: the hand above, the sleeve below
def noise(h,w,cell,oct=4,gain=.5,seed=0,wrap=False):
    r=np.random.default_rng(seed); o=np.zeros((h,w),'f4'); a=1.;t=0.
    for k in range(oct):
        c=max(1.,cell/2**k); 
        if wrap: n=max(1,int(round(w/c))); cx=w/n
        else: n=0; cx=c
        gh,gw=int(np.ceil(h/c))+4,int(np.ceil(w/cx))+4; g=r.random((gh,gw)).astype('f4')
        if wrap: g=g[:,np.arange(gw)%n]
        X,Y=np.meshgrid((np.arange(w)/cx+1).astype('f4'),(np.arange(h)/c+1).astype('f4')); o+=a*cv2.remap(g,X,Y,cv2.INTER_CUBIC); t+=a; a*=gain
    return o/t
ss=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def hand(P):
    V,T,F,FT=load(); J={k:V[np.array(v)].mean(0) for k,v in SK['joints'].items()}
    O,Jp,ax,W=pose(V,J,P); wr0=J['wrist'+S+'____head']; el0=J['lowerarm01'+S+'____head']; A0=norm(wr0-el0); use=W.sum(1)>0; c=V[F].mean(1); d=(c-wr0)@A0; m=use[F].all(1)&(d>-.034)
    F2=F[m]; FT2=FT[m]; k=np.median(T[FT2][:,:,1])<.5; 
    ids=np.unique(F2); mp=-np.ones(len(V),int); mp[ids]=np.arange(len(ids)); return V[ids],O[ids],mp[F2],T,FT2,J,Jp,ax
def frame(Jp,N0):
    wr=Jp['wrist'+S+'h']; el=Jp['lowerarm01'+S+'h']; Y=norm(wr-el); mid=Jp['finger3-1'+S+'h']; i=Jp['finger2-1'+S+'h']; q=Jp['finger5-1'+S+'h']; n=np.cross(mid-wr,i-q); n=n if np.dot(n,N0)>0 else -n; Z=norm(n-Y*np.dot(n,Y)); X=np.cross(Y,Z); return wr,np.stack([X,Y,Z])
# where a place of the old sheet lies on the new one (pixels, y down); the short piece of forearm goes to a corner, the sleeve covers it
X0,X1,Y0,Y1=1166.,1565.,2048-404.,2048-21.; K=min((AW-10)/(X1-X0),(HH-10)/(Y1-Y0))
def place(T):
    x=T[:,0]*2048; y=(1-T[:,1])*2048; arm=y<1000; o=np.stack([(x-X0)*K+5,(y-Y0)*K+5],1); o[arm]=np.stack([(x[arm]-1449)*.4+8,(y[arm]-278)*.4+8],1); return o
def spread(F,uv,Q,w,h):
    """the values Q of the corners F, laid out on the sheet"""
    C=Q.shape[1]; img=np.zeros((h,w,C),'f4'); on=np.zeros((h,w),bool); T=[(f[a],f[b],f[c]) for f in F for a,b,c in ((0,1,2),(0,2,3))]
    for t in T:
        p=uv[list(t)]; q=Q[list(t)]; x0,y0=np.floor(p.min(0)-1).astype(int); x1,y1=np.ceil(p.max(0)+1).astype(int); x0=max(x0,0);y0=max(y0,0);x1=min(x1,w-1);y1=min(y1,h-1)
        if x1<x0 or y1<y0: continue
        d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
        if abs(d)<1e-9: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); a=((p[1,0]-gx)*(p[2,1]-gy)-(p[2,0]-gx)*(p[1,1]-gy))/d; b=((p[2,0]-gx)*(p[0,1]-gy)-(p[0,0]-gx)*(p[2,1]-gy))/d; e=1-a-b; m=(a>=-.03)&(b>=-.03)&(e>=-.03)
        if m.any(): v=a[...,None]*q[0]+b[...,None]*q[1]+e[...,None]*q[2]; img[y0:y1+1,x0:x1+1][m]=v[m]; on[y0:y1+1,x0:x1+1]|=m
    return img,on
def fill(img,on,n=24):
    """carry the edge colours outwards, so that nothing shines through at the seams"""
    img=img.copy(); on=on.copy(); k=np.ones((3,3),'f4')
    for _ in range(n):
        w=cv2.filter2D(on.astype('f4'),-1,k,borderType=cv2.BORDER_CONSTANT); s=cv2.filter2D(img*on[...,None],-1,k,borderType=cv2.BORDER_CONSTANT); s=s if s.ndim==3 else s[...,None]; new=(~on)&(w>0); img[new]=s[new]/w[new][:,None]; on|=new
    return img
NAIL={1:(-.0005,.0067,-.0077,.0057),2:(.0005,.0049,-.0101,.0066),3:(.0009,.0051,-.0100,.0066),4:(.0002,.0052,-.0084,.0062),5:(.0003,.0039,-.0053,.0037)} # across: middle, half; along the finger from its end: middle, half
def skin(V0,F,T,FT,J):
    """colour, relief (mm) and roughness, worked out from where every point lies on the hand at rest"""
    a0,b0,u0,f0=subdivide(V0,F,T,FT); n0=normals(a0,b0); uv=place(u0); key=f0.reshape(-1); vi=b0.reshape(-1); Q=np.zeros((len(u0),6)); Q[key]=np.hstack([a0[vi],n0[vi]]); M,on=spread(f0,uv,Q,AW,HH); P=M[...,:3]; N=norm(M[...,3:])
    tex=cv2.imread(H+'ara/package/assets/textures/skin_young_asian_male_bare.jpg').astype('f4')/255; gx,gy=np.meshgrid(((np.arange(AW)-5)/K+X0).astype('f4'),((np.arange(HH)-5)/K+Y0).astype('f4')); ph=cv2.remap(tex,gx,gy,cv2.INTER_CUBIC); ph=cv2.bilateralFilter(ph,9,.05,5); lin=np.power(np.clip(ph,0,1),2).astype('f4')
    h=lambda b: J[b+S+'____head']; t=lambda b: J[b+S+'____tail']; wr=h('wrist'); mid=h('finger3-1'); Fd=norm(mid-wr); side=norm(h('finger2-1')-h('finger5-1')); Nn=norm(np.cross(Fd,side)); Nn=Nn if np.dot(t('finger3-3')-mid,Nn)>0 else -Nn # out of the palm
    inn=N@Nn; w=on.astype('f4'); blur=lambda i,r: cv2.GaussianBlur((i*w[...,None]).astype('f4'),(0,0),r)/np.maximum(cv2.GaussianBlur(w,(0,0),r),1e-3)[...,None]
    ends=np.min([np.linalg.norm(P-t(f'finger{f}-3'),axis=2) for f in range(1,6)],0); edge=(ss(0,30,cv2.distanceTransform(on.astype('u1'),cv2.DIST_L2,5))*ss(.010,.024,ends)).astype('f4')
    k=ss(-.85,.85,inn).astype('f4')[...,None]; low=blur(lin,30); wide_=blur(lin,110); fine=np.clip(lin/np.maximum(low,1e-3),.6,1.5); mid_=np.clip(low/np.maximum(wide_,1e-3),.7,1.35); L_=lambda i,q: i*q+(i@np.array([.12,.58,.30],'f4'))[...,None]*(1-q); fine=L_(fine,.55); mid_=L_(mid_,.40); fine=(1+(fine-1)*.95*edge[...,None])*(1+(mid_-1)*.60*edge[...,None])
    BACK=np.array([.520,.592,.775]); PALM=np.array([.575,.630,.815]); base=BACK**2*(1-k)+PALM**2*k # b g r
    mott=noise(HH,AW,150,4,.55,11)-.5; base=base*(1+mott[...,None]*np.array([.16,.20,.10])); c=base*fine
    rel=np.zeros((HH,AW),'f4'); ro=np.full((HH,AW),.70,'f4'); tone=lambda c,m,col: c*(1-m[...,None])+c*np.array(col)*m[...,None]
    pore=noise(HH,AW,5.2,2,.6,21); lines=1-np.abs(noise(HH,AW,9,3,.6,22)*2-1); grain=(pore-.5)*.030+(ss(.70,.98,lines))*-.022; rel+=grain*(1-.35*ss(0,.6,inn))
    red=np.zeros((HH,AW),'f4'); nailm=np.zeros((HH,AW),'f4'); wob=noise(HH,AW,40,3,.5,31)-.5; wob2=noise(HH,AW,14,3,.5,32)-.5
    for f in range(1,6):
        js=[h(f'finger{f}-1'),h(f'finger{f}-2'),h(f'finger{f}-3'),t(f'finger{f}-3')]; best=None
        # which finger a point belongs to
        dist=np.full((HH,AW),9.,'f4'); 
        for a,b in zip(js,js[1:]): e=b-a; s=np.clip(((P-a)@e)/np.dot(e,e),0,1); dist=np.minimum(dist,np.linalg.norm(P-a-s[...,None]*e,axis=2))
        mine=on&(dist<(.0155 if f==1 else .0118)); d=norm(js[3]-js[2]); up=norm(side-Nn*.15) if f==1 else -Nn
        for q,(j,amp,wid) in enumerate(((js[1],1.,.0066),(js[2],.75,.0046))): # folds over the knuckles
            if f==1 and q==0: continue
            e=norm(js[q+2]-js[q]); u=norm(up-e*np.dot(up,e)); cr=np.cross(e,u); s=(P-j)@e; x=(P-j)@cr; top=ss(.15,.65,N@u)*mine; s2=s+x*x*(-16 if q==0 else 14)+wob*.0016+wob2*.0007; env=np.exp(-(s/wid)**2)*top; fr=2*np.pi/(.00235 if q==0 else .0021); fold=np.power(np.clip(.5+.5*np.cos(s2*fr*(1+.25*wob)+wob*9+wob2*2.2),0,1),4)*ss(.30,.62,noise(HH,AW,26,2,.5,40+f*2+q)); rel+=env*(-fold*.24+.08)*amp; red=np.maximum(red,env*.55*amp); c=tone(c,env*fold*.26*amp,[.70,.72,.82])
            low=ss(.15,.6,-(N@u))*mine; g=np.exp(-((s+wob*.0012+(.0012 if q else 0))/.00055)**2)+.6*np.exp(-((s-.0022+wob*.001)/.0005)**2); rel-=low*g*.26; c=tone(c,low*g*.40,[.60,.62,.80]) # and the creases inside
        tipn=ss(.016,.003,np.linalg.norm(P-js[3],axis=2))*mine; red=np.maximum(red,tipn*.8)
        cx,hw,cs,hl=NAIL[f]; u=norm(up-d*np.dot(up,d)); cr=np.cross(d,u); x=((P-js[3])@cr-cx)/hw; s=((P-js[3])@d-cs)/hl; r=np.power(np.abs(x)**2.7+np.abs(s)**2.7,1/2.7); n=ss(1.02,.94,r)*(N@u>.25)*mine; nailm=np.maximum(nailm,n)
        col=np.power(np.array([.665,.690,.865]),2); lun=ss(-.52,-.72,s+.25*x*x)*ss(1.05,.6,np.abs(x)); free=ss(.80,.90,s); nc=col*(1+.02*np.sin(x*22+wob*4))[...,None]; nc=nc*(1-lun[...,None]*.5)+np.power(np.array([.80,.82,.90]),2)*lun[...,None]*.5; nc=nc*(1-free[...,None])+np.power(np.array([.82,.87,.92]),2)*free[...,None]; c=c*(1-n[...,None])+nc*n[...,None]; ro=ro*(1-n)+.46*n
        rim=np.exp(-((r-1.05)/.05)**2)*(N@u>.1)*mine; c=tone(c,rim*.40,[.60,.62,.80]); rel=rel*(1-n)+n*(.02*np.sin(x*30))*.4; rel-=rim*.16
    # sinews to the four fingers, and two veins between them
    back=ss(.2,.75,-inn)
    for f in range(2,6): a,b=wr+Fd*.012,h(f'finger{f}-1'); e=norm(b-a); L=np.linalg.norm(b-a); s=(P-a)@e; x=np.linalg.norm(np.cross(P-a,e)-np.outer(np.zeros(1),e)[0],axis=2) if False else np.abs((P-a)@np.cross(e,Nn)); rel+=np.exp(-(x/.0021)**2)*ss(.010,.035,s)*ss(L+.004,L-.012,s)*back*.55; red=np.maximum(red,np.exp(-np.linalg.norm(P-b,axis=2)**2/(.0085)**2)*back*.62)
    for a,b,am in ((wr+side*.010+Fd*.02,(h('finger2-1')+h('finger3-1'))/2-Fd*.012,.012),(wr-side*.012+Fd*.022,(h('finger4-1')+h('finger5-1'))/2-Fd*.012,.012)): e=norm(b-a); L=np.linalg.norm(b-a); s=(P-a)@e; x=(P-a)@np.cross(e,Nn)+.0035*np.sin(s*110+1)+wob*.006; v=np.exp(-(x/.0015)**2)*ss(0,.014,s)*ss(L+.002,L-.014,s)*back; rel+=v*.42; c=tone(c,v*.30,[1.10,1.02,.80])
    c=tone(c,np.clip(red,0,1)*.50*(1-nailm),[.84,.83,1.06]); mean=lambda m: c[m].mean(0)
    c=c*np.array([1.30,1.15,.985]); return c,rel,np.clip(ro+(pore-.5)*.16*(1-nailm),.25,1),on,(a0,b0,u0,f0)
def relief(rel,mx,my=None,k=1.):
    """height in millimetres; mx, my: size of a point across and down -> the slope the shader wants"""
    rel=rel.astype('f4'); my=my or mx; gx=cv2.Sobel(rel,cv2.CV_32F,1,0,ksize=3)/8/mx*k; gy=cv2.Sobel(rel,cv2.CV_32F,0,1,ksize=3)/8/my*k; n=np.dstack([-gx,-gy,np.ones_like(gx)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return n
SW=AH-HH-10 # height of the strip for the sleeve
def sleeve():
    """a dark sweatshirt: a ribbed cuff, and the cloth that slides together above the elbow when the arms go up"""
    nt=64; L=[]; r=np.random.default_rng(12); g=lambda x: np.exp(-x*x)
    # along the arm: (y, half width, half depth, v on the strip). starts inside, comes round the edge of the cuff, goes down to the elbow
    prof=[(-.052,.0262,.0213),(-.030,.0268,.0222),(-.0195,.0280,.0232),(-.0172,.0290,.0243),(-.0165,.0303,.0256),(-.0178,.0317,.0270),(-.0210,.0325,.0278),(-.028,.0327,.0280),(-.036,.0326,.0280),(-.044,.0326,.0280),(-.052,.0328,.0282),(-.058,.0332,.0286),(-.0620,.0342,.0296),(-.0628,.0362,.0316),(-.0618,.0385,.0338),(-.0625,.0408,.0362),(-.0655,.0428,.0384)]
    y=-.0655; 
    while y>-.43: y-=.0052; k=ss(-.0655,-.11,y); e=ss(-.10,-.43,y); prof.append((y,.0428+.0060*k+.0080*e,.0384+.0070*k+.0090*e))
    prof=np.array(prof); th=np.linspace(0,2*np.pi,nt+1); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))]; v=d/d[-1]
    # folds: ridges that go part of the way round, some leaning
    A=np.zeros((len(prof),nt+1)); fo=[]
    for i in range(30): fo.append((-.078-.34*(i/30)**1.15+r.normal(0,.004),r.uniform(0,2*np.pi),r.uniform(.7,1.7),r.uniform(-.022,.022),r.uniform(.0050,.0105),r.uniform(.45,1.)*(.0052-.0018*(i/30))))
    def folds(Y,TH):
        o=np.zeros_like(Y)
        for (s0,p,w,lean,wd,am) in fo:
            a=(TH-p+np.pi)%(2*np.pi)-np.pi; x=(Y-s0-lean*a-.004*np.sin(a*2+p))/wd; o+=am*g(a/w)*(np.exp(-x*x)-.55*np.exp(-((x+1.5)/1.1)**2))
        return o
    Y=np.repeat(prof[:,0:1],nt+1,1); TH=np.repeat(th[None],len(prof),0); amp=ss(-.064,-.078,Y)*(np.arange(len(prof))>13)[:,None]; D=folds(Y,TH)*amp+.0010*np.sin(TH*3+1)*ss(-.02,-.05,Y); sag=-.0040*ss(-.10,-.30,Y) # hangs a little
    X=np.stack([(prof[:,1:2]+D)*np.cos(TH),Y+.0016*np.sin(TH*2+.6)*ss(-.06,-.07,Y),(prof[:,2:3]+D)*np.sin(TH)+sag],2); V=X.reshape(-1,3); q=lambda i,j: i*(nt+1)+j
    F=np.array([(q(i,j),q(i,j+1),q(i+1,j+1),q(i+1,j)) for i in range(len(prof)-1) for j in range(nt)]); uv=np.stack([np.tile(th/(2*np.pi)*(AW-1)+.5,len(prof)),np.repeat(HH+6+v*(SW-2),nt+1)],1)
    a=X[1:]-X[:-1]; N=np.zeros_like(X); tu=np.roll(X[:,:-1],-1,1)-np.roll(X[:,:-1],1,1); tu=np.concatenate([tu,tu[:,:1]],1); tv=np.gradient(X,axis=0); N=norm(np.cross(tu,tv)); 
    if np.mean(np.sum(N[20:]*np.stack([np.cos(TH[20:]),0*TH[20:],np.sin(TH[20:])],2),2))<0: N=-N; F=F[:,::-1]
    # the strip: colour, relief, roughness
    yy=np.interp((np.arange(AH-HH)-6)/(SW-2),v,prof[:,0]); inside=((np.arange(AH-HH)-6)/(SW-2)<v[4])[:,None]; yp=np.repeat(yy[:,None],AW,1); tp=np.repeat((np.arange(AW)/AW*2*np.pi)[None],AH-HH,0); cuff=(yp>-.0600)
    n1=noise(AH-HH,AW,64,4,.55,51,True); n2=noise(AH-HH,AW,3.2,2,.6,52,True); rib=.5+.5*np.cos(tp*58+(n1-.5)*1.6); rib=np.where(cuff,rib,0); knit=np.where(cuff,0,1)
    col=np.array([.120,.104,.098])[None,None]*(1+(n1-.5)*.35+(n2-.5)*.30)[...,None]; col=col*(np.where(cuff,.62+.50*rib,1.)[...,None]); seam=np.exp(-((yp+.0626)/.0016)**2); col=col*(1-.45*seam)[...,None]*np.where(inside,.55,1.)[...,None]
    small=np.zeros_like(yp); r2=np.random.default_rng(5)
    for i in range(70): s0,p,w,le,wd,am=r2.uniform(-.42,-.07),r2.uniform(0,2*np.pi),r2.uniform(.18,.6),r2.uniform(-.03,.03),r2.uniform(.0018,.0040),r2.uniform(.25,.8); a=(tp-p+np.pi)%(2*np.pi)-np.pi; small+=am*np.exp(-(a/w)**2)*np.exp(-((yp-s0-le*a)/wd)**2)
    rel=np.where(cuff,rib*.55,small)+(n2-.5)*.10-seam*.6; mm=2*np.pi*46/AW; my=d[-1]*1000/(SW-2); nor=relief(rel,mm,my,.8); return V,F,uv,N.reshape(-1,3),col**1,nor,np.full(yp.shape,.93,'f4')
def shade(V,N,F,nd=420,bias=.0011):
    import ctypes; l=ctypes.CDLL(H+'ao.so'); T=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]]).astype('i4').copy(); v=V.astype('f4').copy(); n=N.astype('f4').copy(); o=np.zeros(len(v),'f4'); p=lambda a,t: a.ctypes.data_as(ctypes.POINTER(t)); l.ao(p(v,ctypes.c_float),p(n,ctypes.c_float),len(v),p(T,ctypes.c_int),len(T),nd,ctypes.c_float(bias),ctypes.c_float(.30),p(o,ctypes.c_float)); return o
def make(P,out,twist=0):
    V0,V1,F1,T,FT,J,Jp,ax=hand(P); wr,B=frame(Jp,ax[2]); Vm=(V1-wr)@B.T; a,b,u,fu=subdivide(Vm,F1,T,FT); n=normals(a,b); c,rel,ro,on,_=skin(V0,F1,T,FT,J); uvh=place(u)
    if np.dot(np.cross(a[b[0][1]]-a[b[0][0]],a[b[0][2]]-a[b[0][0]]),n[b[0][0]])<0: b=b[:,::-1]; fu=fu[:,::-1]
    sv,sf,suv,sn,scol,snor,sro=sleeve(); A=shade(np.vstack([a,sv]),np.vstack([n,sn]),np.vstack([b,sf+len(a)])); ah,as_=A[:len(a)],A[len(a):]
    col=np.zeros((AH,AW,3),'f4'); nor=np.zeros((AH,AW,3),'f4'); nor[...,2]=1; rough=np.full((AH,AW),.6,'f4')
    # shadows between the fingers go red, not grey
    key=fu.reshape(-1); vi=b.reshape(-1); Q=np.ones((len(u),1)); Q[key,0]=ah[vi]; sh,on2=spread(fu,uvh,Q,AW,HH); sh=fill(sh,on2)[...,0]; sh=np.clip(cv2.GaussianBlur(sh.astype('f4'),(0,0),2.),.05,1); c=fill(c.astype('f4'),on); c=c*np.dstack([np.power(sh,1.00),np.power(sh,.90),np.power(sh,.62)])
    col[:HH]=c; nor[:HH]=relief(rel,.26); rough[:HH]=ro
    Q=as_[:,None]; ss_,o3=spread(sf,suv-[0,HH],Q,AW,AH-HH); ss_=fill(ss_,o3)[...,0]; col[HH:]=scol**2*0+(scol*1.)**2*np.power(np.clip(ss_,.04,1),.9)[...,None]; nor[HH:]=snor; rough[HH:]=sro
    # corners: a place in space with its place on the sheet
    K=np.stack([vi,key],1); un,inv=np.unique(K,axis=0,return_inverse=True); inv=inv.reshape(-1); VV=np.vstack([a[un[:,0]],sv]); NN=np.vstack([n[un[:,0]],sn]); UU=np.vstack([uvh[un[:,1]],suv])/[AW,AH]; f=np.vstack([inv.reshape(-1,4),sf+len(un)]); tri=np.vstack([f[:,[0,1,2]],f[:,[0,2,3]]]); print('points',len(VV),'triangles',len(tri)); assert len(VV)<65536
    # neighbours next to each other, so that the graphics chip reads less twice
    order=np.argsort(np.round(VV[tri].mean(1)[:,1]*160)*1000+np.arctan2(VV[tri].mean(1)[:,2],VV[tri].mean(1)[:,0])*100); tri=tri[order]; first=np.full(len(VV),1<<30); np.minimum.at(first,tri.reshape(-1),np.arange(tri.size)); od=np.argsort(first); back=np.empty(len(VV),int); back[od]=np.arange(len(VV)); VV,NN,UU,tri=VV[od],NN[od],UU[od],back[tri]
    vb=np.zeros((len(VV),20),'u1'); vb[:,:12]=VV.astype('<f4').view('u1').reshape(-1,12); vb[:,12:16]=np.round(np.clip(UU,0,1)*65535).astype('<u2').view('u1').reshape(-1,4); n8=np.zeros((len(VV),4),'i1'); n8[:,:3]=np.round(NN*127); vb[:,16:20]=n8.view('u1')
    ci=np.round(np.sqrt(np.clip(col,0,1))*255).astype('u1'); ni=np.zeros((AH,AW,3),'f4'); ni[...,2]=nor[...,0]*.5+.5; ni[...,1]=.5-nor[...,1]*-.5; ni[...,0]=rough; ni=np.round(np.clip(ni,0,1)*255).astype('u1')
    e=lambda i,q: cv2.imencode('.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes(); b64=lambda x: base64.b64encode(x).decode(); cw,nw=e(ci,90),e(ni,90); cv2.imwrite('/home/claude/work/shots/palm_c.jpg',ci,[1,93]); cv2.imwrite('/home/claude/work/shots/palm_n.jpg',ni,[1,93])
    s=json.dumps({'v':b64(vb.tobytes()),'i':b64(tri.astype('<u2').tobytes()),'col':b64(cw),'nor':b64(nw)},separators=(',',':')); open(out,'w').write(s); print(out,len(s),len(cw),len(nw),VV.min(0).round(3),VV.max(0).round(3)); return VV,NN,UU,tri,ci
