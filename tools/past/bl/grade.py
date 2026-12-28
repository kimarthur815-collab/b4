# from the light that Blender worked out to a picture: add up the lamps, let what is bright bleed a little into the air, and bring it into what a screen can show
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np,sys
O='/home/claude/cut/bl/out/'
import OpenEXR
def whole(n): c=OpenEXR.File(O+n+'.exr').channels(); a=(c.get('RGBA') or c.get('RGB') or next(iter(c.values()))).pixels; return a.astype(np.float32)
def load(n): return whole(n)[:,:,2::-1].copy() # blue green red
def tint(r,g,b): return np.array([b,g,r],np.float32)
def add(L): return sum(load(n)*np.asarray(k,np.float32) for n,k in L)
def bloom(x,k=.10,cap=30.):
    h,w=x.shape[:2]; y=np.minimum(x,cap); o=np.zeros_like(x); q=cv2.resize(y,(w//4,h//4),interpolation=cv2.INTER_AREA)
    for s,a in ((2.5,.45),(7,.30),(20,.25)): o+=cv2.resize(cv2.GaussianBlur(q,(0,0),s),(w,h),interpolation=cv2.INTER_LINEAR)*a
    return x*(1-k)+o*k
def curve(x,e=1.,sat=1.05,lift=0.): # a soft shoulder, colours pale where it is very bright
    x=np.maximum(x*e,0); l=(x@np.array([.0722,.7152,.2126],np.float32))[...,None]; x=l+(x-l)*sat; x=np.maximum(x,0); f=lambda v:(v*(2.51*v+.03))/(v*(2.43*v+.59)+.14); y=f(x*.72); m=np.clip((l-1.5)/8,0,1); y=y*(1-m)+m*np.minimum(1,y.max(2,keepdims=True)*.25+y*.75+.12); return np.clip(np.clip(y,0,1)**(1/2.2)+lift,0,1)
def save(y,p,q=84): cv2.imwrite(p,(y*255+np.random.default_rng(1).random(y.shape[:2]+(1,))-.5).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY if p.endswith('webp') else 1,q])
