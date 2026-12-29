# the picture itself goes back onto what faces the front of her head and chest: finer than what the model was given
import numpy as np,cv2,ctypes,sys,time; t0=time.time()
L=ctypes.CDLL('./ras.so'); C=lambda x:x.ctypes.data_as(ctypes.c_void_p); nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(np.asarray(b)-a),0,1))
def ras(S,W,H): T=np.ascontiguousarray(S.reshape(-1,9),np.float64); z=np.full(W*H,-1e9,np.float32); d=np.full(W*H,-1,np.int32); a=np.zeros(W*H,np.float32); b=np.zeros(W*H,np.float32); L.ras(len(T),C(T),W,H,C(z),C(d),C(a),C(b)); return z,d,a,b
def normals(V,T): f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N=np.zeros_like(V); [np.add.at(N,T[:,k],f) for k in range(3)]; return nz(N)
def samp(im,x,y): 
    o=np.zeros((len(x),im.shape[2]),np.float32)
    for k in range(0,len(x),30000): o[k:k+30000]=cv2.remap(im,x[k:k+30000].astype(np.float32)[None],y[k:k+30000].astype(np.float32)[None],cv2.INTER_LINEAR)[0].reshape(-1,im.shape[2])
    return o
# front view of the model with its own colours, as large as the picture times K. similarity first by outline
K=4; Y0,Y1,X0,X1=56,560,380,650; W,H=(X1-X0)*K,(Y1-Y0)*K
NEWV=np.zeros(0,int); CR=np.loadtxt('crease.txt'); CR=CR[:23]
def heal(V,T,U,o,k,t,B,R):
    # what the wisps have left on cheek and chest, and light threads in the hair, is filled in from what lies around it, along the skin
    from scipy.sparse import coo_matrix,diags; from scipy.sparse.linalg import splu; from geo_axis import axis,Z,C as C_
    im=np.zeros((R*R,3),np.float32); im[:]=o; im=im.reshape(R,R,3); n=len(V); vc=np.zeros((n,3)); cnt=np.zeros(n)
    for j in range(3): np.add.at(vc,T[:,j],samp(im,U[:,j,0]*R-.5,(1-U[:,j,1])*R-.5)); np.add.at(cnt,T[:,j],1)
    vc/=np.maximum(cnt,1)[:,None]; l=vc@np.array([.11,.59,.30]); e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)).tocsr(); A=((A+A.T)>0).astype(float); D=np.asarray(A.sum(1)).ravel(); r=axis(V); z=V[:,2]
    cy=np.interp(z,Z,C_[:,1]); dy=np.abs(V[:,1]-cy); fr=(V[:,0]>.030)&(z<.845)
    bad=(fr&(((z>.774)&(z<.815)&((dy<.0085)|((dy<.017)&(l<172))))|((z>.752)&(z<=.774)&(dy<.013)&(l<172))))|np.isin(np.arange(n),NEWV)
    q=bad.copy()
    for _ in range(3): q=q|(np.asarray(A@q.astype(float)).ravel()>0)
    q&=(fr&(dy<.024))|np.isin(np.arange(n),NEWV); near=q|(np.asarray(A@q.astype(float)).ravel()>0); i=np.where(near)[0]; a=A[i][:,i]; g=np.asarray(a.sum(1)).ravel(); M=np.where(q[i]|((l[i]<115)&(z[i]>.86)),1e-7,1e6); vf=vc.copy(); vf[i]=splu((diags(g+M)-a).tocsc()).solve(M[:,None]*vc[i]); print('healed',q.sum())
    # hair: a thread that is much lighter than all the hair around it
    s_=l.copy(); Dn=diags(1/np.maximum(D,1)); An=Dn@A
    for _ in range(40): s_=An@s_
    h=((s_<70)&(l>s_+11)&((z<.86)|(V[:,0]<.02)))|((s_<112)&(l>s_+6)&(V[:,0]<-.004)&(V[:,2]>.60)&(z<.93)&(np.abs(V[:,1])>.042))|((s_<118)&(l>s_+8)&(V[:,1]>.040)&(z>.70)&(z<.812)&(V[:,0]>.03)); hw=h.astype(float)
    for _ in range(2): hw=np.maximum(hw,An@hw*1.6)
    hw=np.clip(hw,0,1)*(s_<np.where((V[:,0]<-.004)|((V[:,1]>.040)&(z>.70)&(z<.812)),120,72)); vf=vf*(1-hw[:,None])+np.minimum(vf,np.array([31,29,28.]))*hw[:,None]; vw=np.maximum(q.astype(float),hw); Aq=An@vw; vw=np.maximum(vw*.999,np.where(q,1,Aq)); print('hair',h.sum())
    S=np.stack([U[...,0]*R-.5,(1-U[...,1])*R-.5,np.zeros(U.shape[:2])],-1); j=np.where(vw[T].max(1)>.02)[0]; _,ii,a_,b_=ras(S[j],R,R); kk=np.where(ii>=0)[0]; tt=j[ii[kk]]; BB=np.stack([1-a_[kk]-b_[kk],a_[kk],b_[kk]],1); w=np.einsum('nk,nk->n',BB,vw[T[tt]]); c=np.einsum('nk,nkj->nj',BB,vf[T[tt]]); c+=np.random.default_rng(1).normal(0,1.6,(len(c),1)); o[kk]=o[kk]*(1-w[:,None])+c*w[:,None]; global FLAT; FLAT=np.zeros(R*R,np.float32); w2=np.einsum('nk,nk->n',BB,np.maximum(np.where(q,1.,0),An@q.astype(float))[T[tt]]); FLAT[kk]=w2
def side(o,k,P,N_,lock,px,big,R):
    y,z,x=P[:,1],P[:,2],P[:,0]; ink=np.array([27,25,25.],np.float32); rng=np.random.default_rng(7)
    # the colour of her skin at every height, taken where the picture shows it plainly
    zs=np.arange(.862,.962,.002); lz=np.interp(zs,[.862,.898,.905,.941,.948,.962],[-.0205,-.0215,-.0285,-.0285,-.0225,-.0225]); q=px(np.stack([np.zeros(len(zs)),lz+.0015,zs],1)); X=(q[:,0]-X0)*K; Y=(q[:,1]-Y0)*K; t=np.array([np.median(big[int(b)-8:int(b)+8,int(a)-8:int(a)+8].reshape(-1,3),axis=0) for a,b in zip(X,Y)]); use=(zs<.872)|((zs>.8885)&(zs<.901))|(zs>.9475)
    from scipy.ndimage import gaussian_filter1d as gf; tone=np.stack([np.interp(z,zs,gf(np.interp(zs,zs[use],t[use][:,c]),3)) for c in range(3)],1)
    xh=np.interp(z,CR[:,0],CR[:,2]); yh=np.interp(z,CR[:,0],CR[:,3]); gh=np.interp(z,CR[:,0],gf(CR[:,1],1)); g=np.arctan2(-y,x+.012); rh=np.hypot(xh+.012,yh)
    lim=np.interp(z,[.862,.898,.905,.941,.948,.962],[-.0205,-.0215,-.0285,-.0285,-.0225,-.0225]); a=ss(lim+.0014,lim-.0030,y)*ss(.858,.868,z)*(1-ss(.972,.982,z))*(x>-.03)*(y>-.085)*(y<-.004)
    shade=1-.09*ss(-.028,-.044,y); c=tone*shade[:,None]*np.array([1,.99,.985]); c=c+rng.normal(0,1.5,(len(c),1))
    # how far from the line where the hair begins, on the side of the skin. above the brow the line runs up to the parting
    dist=np.where(z<.942,(gh-g)*rh,0); yl=np.interp(z,[.934,.942,.950,.962,.975,.984],[-.0412,-.0400,-.0375,-.0300,-.0185,-.004]); d2=y-yl; m=ss(.936,.946,z); dist=dist*(1-m)+d2*m
    # single hairs lie over the edge, along it
    f1=np.sin(dist*2*np.pi/.00075+1.1*np.sin(z*330)+2.0*np.sin(z*95+1)); f2=np.sin(dist*2*np.pi/.0013+1.7*np.sin(z*210+2)); h=ss(.0009,-.0004,dist); h=np.maximum(h,ss(.25,.75,f1*.6+f2*.4-dist/.0032)*(dist>0))
    sh=.20*ss(.0085,.0,dist)*(1-h); c=c*(1-sh[:,None]); s_=1+.10*np.sin(g*1500+2*np.sin(z*40)); hair=ink*s_[:,None]; deep=ss(-.004,-.010,dist); old=o[k]; lo=old@np.array([.11,.59,.30]); hair=hair*(1-deep[:,None]*(lo<60)[:,None])+old*(deep*(lo<60))[:,None]; c=c*(1-h[:,None])+hair*h[:,None]; o[k]=o[k]*(1-a[:,None])+c*a[:,None]
    # the parting is a thin line, no more
    p=(z>.9715)&(np.abs(y)<.036)&(N_[:,2]>-.2); l=o[k]@np.array([.11,.59,.30]); fore=(z<.9735)&(np.abs(y+.001)<.020)&(x>.052); b=p*(~fore)*ss(46,80,l); line=np.exp(-((y+.0008-.0)/.0010)**2)*(x<.062); o[k]=o[k]*(1-b[:,None]*(1-.45*line[:,None]))+ink*1.15*(b*(1-.45*line))[:,None]
def paint(mesh,col,out,SC=None):
    d=np.load(mesh); global LK_; LK_=d['lock'].astype(np.float64); V,T,U=d['V'].astype(np.float64),d['T'],d['UL'].astype(np.float64); N=normals(V,T); im=cv2.imread(col).astype(np.float32); R=im.shape[0]; pic=cv2.imread('clean.png')
    s,cy,cz=1411.,512.,66. # pixels a metre, where y=0 is, where the top is
    px=lambda P:np.stack([cy+P[...,1]*s,cz+(1.0-P[...,2])*s],-1)
    q=px(V); S=np.stack([(q[:,0]-X0)*K,(q[:,1]-Y0)*K,V[:,0]],1)[T]; m=V[T][:,:,2].max(1)>.70; idx=np.where(m)[0]; z,i,a,b=ras(S[idx],W,H); k=np.where(i>=0)[0]; t=idx[i[k]]; B=np.stack([1-a[k]-b[k],a[k],b[k]],1); uv=np.einsum('nk,nkj->nj',B,U[t]); own=np.full((H*W,3),208,np.float32); own[k]=samp(im,uv[:,0]*R-.5,(1-uv[:,1])*R-.5); own=own.reshape(H,W,3)
    big=cv2.resize(pic[Y0:Y1,X0:X1],(W,H),interpolation=cv2.INTER_LANCZOS4)
    # how far every point of the model lies from the same point of the picture
    g=lambda x:cv2.createCLAHE(2.,(8,8)).apply(cv2.cvtColor(np.clip(x,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)); f=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f.setFinestScale(2); f.setPatchSize(16); A,Bp=g(own),g(big); F=f.calc(A,Bp,None); F=cv2.GaussianBlur(cv2.medianBlur(F,5),(0,0),7)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); w=cv2.remap(big,xx+F[...,0],yy+F[...,1],cv2.INTER_LINEAR); cv2.imwrite('align.jpg',np.hstack([own,w,big])[::2,::2].astype(np.uint8)); print('moved',np.abs(F).mean((0,1)).round(1),np.abs(F).max())
    # a little crisper, with the grain of skin
    big=big.astype(np.float32); big=big+(big-cv2.GaussianBlur(big,(0,0),3.2))*.55; rng=np.random.default_rng(5); gr=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),1.1); gr=gr/gr.std(); big=np.clip(big+gr[...,None]*1.6*(big.mean(2,keepdims=True)>90),0,255)
    # every point of the sheet: where it is on her, whether it faces the front and is seen from there
    Q=np.stack([U[...,0]*R-.5,(1-U[...,1])*R-.5,np.zeros(U.shape[:2])],-1); j=np.where((V[T][:,:,2].min(1)>.655)&(V[T][:,:,0].max(1)>-.01)&(V[T][:,:,2].max(1)<1.01))[0]; _,i,a,b=ras(Q[j],R,R); k=np.where(i>=0)[0]; t=j[i[k]]; B=np.stack([1-a[k]-b[k],a[k],b[k]],1); P=np.einsum('nk,nkj->nj',B,V[T[t]]); n=nz(np.einsum('nk,nkj->nj',B,N[T[t]])); p=px(P); X=(p[:,0]-X0)*K; Y=(p[:,1]-Y0)*K; ok=(X>2)&(X<W-3)&(Y>2)&(Y<H-3)
    zz=samp(np.where(z<-1e8,0,z).reshape(H,W,1),np.clip(X,0,W-1),np.clip(Y,0,H-1))[:,0]; vis=1-ss(.0015,.004,zz-P[:,0]); fl=samp(F,np.clip(X,0,W-1),np.clip(Y,0,H-1)); c=samp(big,np.clip(X+fl[:,0],0,W-1),np.clip(Y+fl[:,1],0,H-1))
    w=ok*vis*ss(.18,.48,n[:,0])*ss(.66,.70,P[:,2])
    # beside the face hair is left as it is; what is skin in the old sheet but hair in the picture stays skin at the edges
    face=np.exp(-((P[:,1]+.003)/.040)**4)*ss(.835,.850,P[:,2])*(1-ss(.955,.975,P[:,2])); w=w*np.maximum(face,(P[:,2]<.86)*1.0*(np.abs(P[:,1])<np.where(P[:,2]<.775,.075,.085)))
    o=im.reshape(-1,3).copy(); 
    # where the wisps have left dark stripes in the old sheet: skin
    old=o[k]; lum=lambda q:q@np.array([.11,.59,.30]); lo_,lc=lum(old),lum(c); low=P[:,2]<.858; w=w*(1-ss(np.where(low&(P[:,2]>.788),12,38),np.where(low&(P[:,2]>.788),30,62),lo_-lc)*(np.hypot(P[:,1]+.035,(P[:,2]-.915)*.8)>.030)); w=w*(1-ss(.880,.846,P[:,2])*ss(75,55,lo_)); w=w*(1-ss(.866,.850,P[:,2])*ss(.022,.032,P[:,1])*(P[:,2]>.775)); w=w*(1-(P[:,2]<.862)*(P[:,2]>.80)*ss(-.022,-.032,P[:,1])*ss(.80,.81,P[:,2]))*(1-ss(38,62,lc-lo_)*(old.mean(1)<75)*(np.abs(P[:,1])>.036)); o[k]=old*(1-w[:,None])+c*w[:,None];
    heal(V,T,U,o,k,t,B,R); side(o,k,P,n,np.einsum('nk,nk->n',B,LK_[T[t]]),px,big,R); _,ia,_,_=ras(Q,R,R); full=ia.reshape(R,R)>=0; nm=cv2.imread('dl/nor.png').astype(np.float32).reshape(-1,3); nm=nm*(1-FLAT[:,None])+np.array([255,128,128],np.float32)*FLAT[:,None]; dist,lab=cv2.distanceTransformWithLabels((~full).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); at=np.zeros(lab.max()+1,np.int64); at[lab[full]]=np.where(full.ravel())[0]; g=np.where((~full.ravel())&(dist.ravel()<9))[0]; o[g]=o[at[lab.ravel()[g]]]; nm[g]=nm[at[lab.ravel()[g]]]; cv2.imwrite('nor2.png',nm.reshape(R,R,3).astype(np.uint8)); o=o.reshape(R,R,3); cv2.imwrite(out,np.clip(o,0,255).astype(np.uint8)); print('painted',(w>.5).sum(),round(time.time()-t0,1),'s')
def COMP(t):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    n=t.max()+1; return cc(coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(n,n)),False)[1][t[:,0]]
def patches():
    # the closed holes get a little place of their own on the sheet
    d=dict(np.load('fix.npz')); U,T,V=d['UL'],d['T'],d['V']; R=4096; h=np.where(np.abs(U).sum((1,2))==0)[0]
    if not len(h): return
    Q=np.stack([U[...,0]*R-.5,(1-U[...,1])*R-.5,np.zeros(U.shape[:2])],-1); _,i,_,_=ras(np.delete(Q,h,0),R,R); fr_=(i.reshape(R,R)<0).astype(np.uint8); fr_[:2]=fr_[-2:]=0; fr_[:,:2]=fr_[:,-2:]=0; free=cv2.erode(fr_,np.ones((57,57))); top=T[h,2]; 
    global NEWV; NEWV=np.unique(T[h]);
    for m in np.unique(COMP(T[h])):
        f=h[COMP(T[h])==m]; y,x=np.argwhere(free>0)[0]; free[max(0,y-60):y+61,max(0,x-60):x+61]=0; P=V[T[f]]; c=P.reshape(-1,3).mean(0); q=(P-c)[:,:,1:]; q=q/np.abs(q).max()*20; U[f,:,0]=(x+.5+q[...,0])/R; U[f,:,1]=1-(y+.5-q[...,1])/R; print('patch',m,x,y,c.round(3))
    d['UL']=U; np.savez('fix.npz',**d)
if __name__=='__main__': patches(); paint('fix.npz','dl/col.png','col2.png')
