# three stills that breathe: a slow push, the lamp that is not steady, dust, and the ground that shakes
import cv2,numpy as np,glob,os,sys
OUT='/home/claude/film/out/'; W='/home/claude/work/beat/'; FPS=16
def still(name,src,n,z0,z1,cx,cy,lamp=None,hits=(),spark=None,shake=None,dust=.0,dark_in=0,dark_out=0,seed=1,gain=1.12):
    a=cv2.imread(W+src,0); h,w=a.shape; a=cv2.GaussianBlur(cv2.resize(a[:int(h*.965),:int(w*.965)],(1600,1200),interpolation=cv2.INTER_CUBIC),(0,0),.8).astype(np.float32)/255*gain; H,Wd=a.shape; rng=np.random.default_rng(seed); d=OUT+name; os.makedirs(d,exist_ok=True); [os.remove(f) for f in glob.glob(d+'/*')]
    yy,xx=np.mgrid[0:H:4,0:Wd:4].astype(np.float32); L=None
    if lamp: r=np.hypot(xx-lamp[0]*Wd,yy-lamp[1]*H)/Wd; L=cv2.resize(np.exp(-(r/.42)**1.3),(Wd,H))
    Z=cv2.GaussianBlur(rng.random((300,700)).astype(np.float32),(0,0),14); Z=(Z-Z.min())/(Z.max()-Z.min()); Z2=cv2.GaussianBlur(rng.random((300,700)).astype(np.float32),(0,0),5); Z2=(Z2-Z2.min())/(Z2.max()-Z2.min())
    fl=1.; 
    for k in range(n):
        t=k/FPS; q=k/max(1,n-1); b=a
        if L is not None: fl+=(1-fl)*.5+rng.normal(0,.030); b=b*(1+(fl-1)*(.35+L*1.0))
        if dust: x0=int(k*2.2)%300; y0=int(k*.6)%80; m=cv2.resize(Z[y0:y0+200,x0:x0+300]*.6+Z2[y0//2:y0//2+200,(x0*2)%380:(x0*2)%380+300]*.4,(Wd,H)); b=b+dust*np.clip(m-.42,0,1)*(.25+(L if L is not None else 1)*.9)
        for th in hits:
            e=t-th
            if 0<=e<.30 and spark: r=np.hypot(xx-spark[0]*Wd,yy-spark[1]*H)/Wd; b=b*(1+cv2.resize(np.exp(-(r/.10)**1.5),(Wd,H))*1.5*np.exp(-e*11))
        s=z0+(z1-z0)*q**1.05; vw,vh=Wd/s,H/s; x0=(Wd-vw)*cx+rng.normal(0,.5); y0=(H-vh)*cy+rng.normal(0,.5); ang=0
        if shake: A=shake(t); x0+=rng.normal(0,1)*A; y0+=rng.normal(0,1)*A; ang=rng.normal(0,1)*A*.0006
        c_,s_=np.cos(ang),np.sin(ang); M=np.float32([[vw/640*c_,-vh/480*s_,x0],[vw/640*s_,vh/480*c_,y0]]); o=cv2.warpAffine(cv2.GaussianBlur(b,(0,0),1.0),M,(640,480),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT); g=1.
        if k<dark_in: g*=k/dark_in
        if k>=n-dark_out: g*=max(0,(n-1-k)/dark_out)
        cv2.imwrite(f'{d}/{k:03d}.png',(np.clip(o*g,0,1)*65535).astype(np.uint16))
def black(name,n): d=OUT+name; os.makedirs(d,exist_ok=True); [os.remove(f) for f in glob.glob(d+'/*')]; [cv2.imwrite(f'{d}/{k:03d}.png',np.full((480,640),700,np.uint16)) for k in range(n)]
HIT1=(.55,1.35,2.15,2.95,3.75)
if __name__=='__main__':
    still('b_work',"work1.jpg",68,1.03,1.13,.62,.70,lamp=(.63,.19),hits=HIT1,spark=(.69,.70),dust=.10,seed=3)
    still('b_quake',"work1.jpg",20,1.16,1.22,.62,.55,lamp=(.63,.19),shake=lambda t:3+44*min(1,t/.5)**2,dust=.5,seed=4)
    black('b_black',10); still('b_fall',"work2.jpg",52,1.10,1.03,.5,.75,lamp=(.77,.17),dust=.55,dark_in=5,seed=5); still('b_hand',"work3.jpg",70,1.03,1.12,.45,.60,dust=.12,dark_in=4,seed=6)
