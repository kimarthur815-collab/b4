# post3.py : the pictures of the third piece as the film wants them: the light comes in from the right; then nothing; then the boot, until the two lamps are switched off
import cv2,numpy as np,glob,os,sys,shutil
OUT='/home/claude/film/out/'; W,H=640,480; A,B,C=36,17,13; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def rd(p): a=cv2.imread(p,-1).astype(np.float32)/65535; return a if a.ndim==2 else a[...,0]
def wr(d,i,y): os.makedirs(OUT+d,exist_ok=True); cv2.imwrite(OUT+d+'/%03d.png'%i,(np.clip(y,0,1)*65535).astype(np.uint16))
def face():
    shutil.rmtree(OUT+'long_c',ignore_errors=True); rng=np.random.default_rng(3); fl=1.
    for i in range(A+B+C):
        y=rd(OUT+'tall_c/%03d.png'%i); fl+=(1-fl)*.4+rng.normal(0,.022)
        if i<A+B:
            edge=W*(1.35-1.75*ss(A-12,A+9,i)); m=ss(-.22*W,.30*W,xx-edge+.10*(yy-H/2)); k=ss(A-13,A+2,i); y=y*((1-k)*.86*fl+k*(.42+.62*m))*(1+.10*k*m); y=y*(1-.20*(1-k)*ss(.5,1.15,np.hypot((xx-W*.40)/W*1.25,(yy-H*.55)/H)))
        else:
            j=i-A-B; k=j/(C-1); g=np.exp(-((xx-W*1.06)/(W*(.34+.40*k)))**2-((yy-H*.80)/(H*.9))**2); y=y*(1.0+.10*k)+g*(.10+.55*k**2.2); 
            if j>=C-2: y=y*(1.25,1.6)[j-C+2]+(.08,.30)[j-C+2]
        wr('long_c',i,y)
def dark(n=12):
    shutil.rmtree(OUT+'long_dark',ignore_errors=True)
    for i in range(n): wr('long_dark',i,np.full((H,W),.012,np.float32))
def boot(n=40,off=33):
    shutil.rmtree(OUT+'long_boot',ignore_errors=True); T='/home/claude/film/tall/boot'; far,tube=rd(T+'_far.png')**2.2,rd(T+'_tube.png')**2.2; h,w=far.shape; rng=np.random.default_rng(8); fl=1.
    Z=cv2.GaussianBlur(rng.random((300,700)).astype(np.float32),(0,0),16); Z=(Z-Z.min())/(Z.max()-Z.min()); Z2=cv2.GaussianBlur(rng.random((300,700)).astype(np.float32),(0,0),6); Z2=(Z2-Z2.min())/(Z2.max()-Z2.min())
    # the air is not clean: what the lamps reach of it
    s=cv2.resize(np.clip(far-.5,0,1),(w//4,h//4),interpolation=cv2.INTER_AREA); air=sum(cv2.GaussianBlur(s,(0,0),q)*g for q,g in ((6,.5),(18,.9),(46,1.6))); air=cv2.resize(air,(w,h),interpolation=cv2.INTER_CUBIC)
    for i in range(n):
        q=i/(n-1); fl+=(1-fl)*.5+rng.normal(0,.03); on=1. if i<off else (.35,.12,.03,.0)[min(3,i-off)]; x0,y0=int(i*2.0),int(i*.5); d=cv2.resize(Z[y0:y0+200,x0:x0+300]*.6+Z2[y0//2:y0//2+200,(x0*2)%380:(x0*2)%380+300]*.4,(w,h),interpolation=cv2.INTER_CUBIC)
        y=(far*.74*fl+air*(.10+.42*np.clip(d-.30,0,1)))*on+tube*1.55*(1 if i<off+2 else (.75,.5,.3,.15,.06)[min(4,i-off-2)]); y=np.clip(y,0,1.2)**(1/2.2); z=1.015+.075*q; M=np.float32([[z,0,(1-z)*w*.44],[0,z,(1-z)*h*.70]]); y=cv2.warpAffine(y,M,(w,h),flags=cv2.INTER_CUBIC); wr('long_boot',i,cv2.resize(y,(W,H),interpolation=cv2.INTER_AREA)*ss(-1,3,i))
if __name__=='__main__':
    face(); dark(); boot()
