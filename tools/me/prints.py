# the marks that a hand leaves on steel: pressed, slipped and dragged down. grown from the same hand that is seen in the glass
from see import *; import json
from scipy.ndimage import gaussian_filter as gf, maximum_filter, gaussian_filter1d as g1, map_coordinates
SK=json.load(open(H+'default.mhskel')); WT=json.load(open(H+'weights.mhw'))['weights']
V,T,G=body()
for n,k in [('asian-male-young',1),('universal-male-young-averagemuscle-averageweight',.45),('universal-male-young-averagemuscle-minweight',.35),('universal-male-young-maxmuscle-averageweight',.20)]: V=morph(V,n,k)
V=V/10*1.05; J={n:V[i].mean(0) for n,i in SK['joints'].items()}; hd=lambda b: J[b+'____head']; tl=lambda b: J[b+'____tail']; S='.L'
wr=hd('wrist'+S); F_=nz(hd('finger3-1'+S)-wr); side=hd('finger2-1'+S)-hd('finger5-1'+S); side=nz(side-F_*(side@F_)); N=np.cross(side,F_); tip=tl('finger3-3'+S)-hd('finger3-1'+S); N=N if N@tip>0 else -N
rot=lambda ax,d:(lambda a,c,s,C:np.array([[c+a[0]**2*C,a[0]*a[1]*C-a[2]*s,a[0]*a[2]*C+a[1]*s],[a[1]*a[0]*C+a[2]*s,c+a[1]**2*C,a[1]*a[2]*C-a[0]*s],[a[2]*a[0]*C-a[1]*s,a[2]*a[1]*C+a[0]*s,c+a[2]**2*C]]))(ax/np.linalg.norm(ax),np.cos(np.radians(d)),np.sin(np.radians(d)),1-np.cos(np.radians(d)))
# laid flat: every joint turned until the finger lies in the plane of the palm, the fingers a little apart
Rm={'w':(np.eye(3),np.zeros(3))}; spread={1:16,2:7,3:0,4:-6,5:-15}
for f in range(1,6):
    par=(np.eye(3),np.zeros(3)); 
    for k in range(1,4):
        a=par[0]@hd(f'finger{f}-{k}'+S)+par[1]; b=par[0]@tl(f'finger{f}-{k}'+S)+par[1]; d=nz(b-a); flat=d-N*(d@N); 
        want=nz(flat)+N*(-.02 if f>1 else .10); want=nz(want); ax=np.cross(d,want); an=np.degrees(np.arcsin(min(1,np.linalg.norm(ax)))); R=rot(ax,an) if an>.01 else np.eye(3)
        if k==1: R=rot(N,spread[f]*(1 if np.dot(np.cross(N,F_),side)>0 else -1))@R
        o=hd(f'finger{f}-{k}'+S); M=R@par[0]; t=a-M@o; par=(M,t); Rm[f'finger{f}-{k}'+S]=par
P=np.zeros_like(V); W=np.zeros(len(V))
for b,l in WT.items():
    if not len(l): continue
    l=np.array(l); i=l[:,0].astype(int); M,t=Rm.get(b,Rm['w']); P[i]+=l[:,1:2]*(V[i]@M.T+t); W[i]+=l[:,1]
P/=np.maximum(W,1e-9)[:,None]; q=P-wr; x=q@side; y=q@F_; z=q@N; f,ft=G['body']; f,_=tri(f,ft); m=(np.abs(q[f].mean(1)@side)<.14)&((q[f].mean(1)@F_)>-.035)&((q[f].mean(1)@F_)<.24)&(np.linalg.norm(q[f].mean(1),axis=1)<.26); f=f[m]
# height of the skin towards the wall, on a grid of .5 mm
h=.0005; X0,X1,Y0,Y1=-.115,.115,-.04,.215; nx,ny=int((X1-X0)/h),int((Y1-Y0)/h); Z=np.full((ny,nx),-9.); 
import ctypes; 
for a,b,c in f:
    A,B,C=[((x[i]-X0)/h,(Y1-y[i])/h,z[i]) for i in (a,b,c)]; x0,x1=int(max(0,min(A[0],B[0],C[0]))),int(min(nx-1,max(A[0],B[0],C[0])+1)); y0,y1=int(max(0,min(A[1],B[1],C[1]))),int(min(ny-1,max(A[1],B[1],C[1])+1)); 
    if x1<=x0 or y1<=y0: continue
    gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); d=(B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1])
    if abs(d)<1e-9: continue
    u=((gx-A[0])*(C[1]-A[1])-(C[0]-A[0])*(gy-A[1]))/d; v=((B[0]-A[0])*(gy-A[1])-(gx-A[0])*(B[1]-A[1]))/d; k=(u>=-1e-4)&(v>=-1e-4)&(u+v<=1.0001); zz=A[2]+(B[2]-A[2])*u+(C[2]-A[2])*v; s=Z[y0:y1+1,x0:x1+1]; s[k&(zz>s)]=zz[k&(zz>s)]
on=Z>-8; z0=np.where(on,Z,Z[on].min()-.03); env=maximum_filter(z0,size=int(.020/h)); env=gf(env,.010/h); wn=np.linspace(0,1,ny)[:,None]; press=np.clip((.0052-(env-z0))/.0052,0,1)*on; press=gf(press,1.2); press*=np.clip((np.arange(ny)[::-1][:,None]*h+Y0+.030)/.02,0,1)
r=np.random.default_rng(8); 
def nz2(shape,sc,oc=4):
    o=np.zeros(shape); a=1; s=0
    for _ in range(oc): g_=r.random((int(shape[0]/sc)+4,int(shape[1]/sc)+4)); o+=a*cv2.resize(g_,(int(g_.shape[1]*sc),int(g_.shape[0]*sc)),interpolation=cv2.INTER_CUBIC)[:shape[0],:shape[1]]; s+=a; a*=.55; sc=max(1.6,sc/2.1)
    return o/s
def ink(p,dry=.0):
    # thick at the rim, where it was pressed out to, thin and torn in the middle, where the skin came off again
    n=nz2(p.shape,60); n2=nz2(p.shape,7,3); n3=nz2(p.shape,15,4); n3=np.clip((n3-.5)*3.4+.5,0,1); m=p*1.25-.32*(n-.35)*1.6-(n2-.5)*.55-dry; m=np.clip(m*2.2,0,1)*np.clip((p-.03)/.14,0,1); e=np.clip(m-gf(m,4.5),0,1); web=np.clip(1-np.abs(n2-.5)*9,0,1)
    return np.clip(m*(.26+.50*n3+.20*web)*(.72+.56*n)+e*.95*m,0,1)
Hh,Ww=512,512; TILE=.24
def place(p,w_px,h_px,mm,cx,cy,ang,sc=1.):
    """onto a tile: mm per pixel, middle of the hand"""
    M=cv2.getRotationMatrix2D((nx/2,ny*.52),ang,sc*h*1000/mm); M[0,2]+=cx-nx/2; M[1,2]+=cy-ny*.52; return cv2.warpAffine(p.astype('f4'),M,(w_px,h_px),flags=cv2.INTER_AREA)
mm=TILE*1000/256; L0=np.zeros((512,512)); pp=press; fing=press.copy(); yy=np.arange(ny)[:,None]*h; palm_y=Y1-.098; fing*=np.clip((palm_y-yy)/.006,0,1)
A0=ink(place(pp,256,256,mm,128,142,0,.93)); L0[:256,:256]=A0
b=place(pp,256,256,mm,124,128,-4,.93); b2=np.maximum.reduce([np.roll(b,k,0)*(1-k/46) for k in range(0,44,3)]); L0[:256,256:]=np.clip(ink(b*.95)+.55*ink(np.maximum(b2-b*.3,0)*.8,.12),0,1)
c=place(pp*np.clip(1.15-nz2(pp.shape,150,2)*1.1,0,1),256,256,mm,128,142,6,.93); L0[256:,:256]=ink(c,.10)
d=place(fing,256,256,mm,128,134,2,.93); L0[256:,256:]=ink(np.maximum.reduce([np.roll(d,k,0)*(1-k/120) for k in range(0,100,4)])*.8,.06)*np.clip(1.2-np.arange(256)[:,None]/230,0,1)
# long ones: pulled down until there is nothing left in the hand
L1=np.zeros((512,512)); mm2=TILE*1000/170
for t,(ang,ln,only) in enumerate(((3,330,0),(-7,390,1),(0,240,0))):
    q_=place(fing if only else pp,170,512,mm2,85,92,ang,.90); st=g1(r.random(170),1.1); st=np.clip((st-st.min())/(st.max()-st.min())*1.5-.15,0,1); wob=g1(r.normal(size=512),26)*28; o=q_.copy(); col_=np.zeros_like(q_)
    for k in range(0,ln,2): s=np.roll(q_,k,0); s[:k]=0; s=np.roll(s,int(round(wob[min(511,k)])),1); col_=np.maximum(col_,s*(1-k/ln)**1.15*(.30+.70*st[None])); 
    L1[:,t*170:t*170+170]=np.clip(ink(q_*.9)*.9+ink(col_*.95,.02)*.85,0,1)*np.clip((np.arange(170)[None]*(169-np.arange(170)[None]))/600.,0,1)
im=np.hstack([L0,L1]); im=np.round(np.clip(im,0,1)*255).astype('u1'); cv2.imwrite('../out/prints.png',255-im); import base64,io; from PIL import Image; b=io.BytesIO(); Image.fromarray(im).save(b,'WEBP',quality=82,method=6); json.dump({'prints':base64.b64encode(b.getvalue()).decode()},open('/home/claude/b4-no-exit/m/d/prints4.json','w')); print(im.shape,len(b.getvalue()))
