# what stands before one after the second wrong answer. the picture is upright, a screen is wide: the wall goes on to the left, the dark car park to the right. nothing of her is touched
import cv2,numpy as np
from key import file
a=cv2.imread(file('ghost'))[:,:,:3].astype(np.float32); H,W=a.shape[:2]; X0=694; TW=2400; R=np.random.default_rng(5); out=np.zeros((H,TW,3),np.float32); out[:,X0:X0+W]=a
yb=lambda x:207+.183*x; yg=lambda x:532-.040*x    # where the white ends, where the groove runs (x counted from the picture's own left edge)
# ---------- left: the same wall, further on. its grain is taken from a piece where no hair lies over it
g=a[300:500,6:226]; g=g-cv2.GaussianBlur(g,(0,0),18); w=a[20:190,6:226]; w=w-cv2.GaussianBlur(w,(0,0),18)
def grain(t,h,wd,seed):
    r=np.random.default_rng(seed); o=np.zeros((h,wd,3),np.float32); s=np.zeros((h,wd,1),np.float32); th,tw=t.shape[:2]; k=np.outer(np.hanning(th),np.hanning(tw)).astype(np.float32)[:,:,None]+1e-3
    for y in range(-th//2,h,th//2):
        for x in range(-tw//2,wd,tw//2):
            p=t[::r.choice((1,-1)),::r.choice((1,-1))]; y0,x0=max(0,y),max(0,x); y1,x1=min(h,y+th),min(wd,x+tw); q=(slice(y0-y,y1-y),slice(x0-x,x1-x)); o[y0:y1,x0:x1]+=p[q]*k[q]; s[y0:y1,x0:x1]+=k[q]**2
    return o/np.sqrt(s)
E=X0+60; xs=np.arange(E)-X0; yy=np.arange(H)[:,None].astype(np.float32); G=grain(g,H,E,1)*.62; Wt=grain(w,H,E,2)*.7
def column(c,y0,y1): return np.median(a[y0:y1,4:60].reshape(-1,3),0)
top=column(0,20,180); gr=np.stack([np.median(a[y:y+30,4:60].reshape(-1,3),0) for y in range(240,900,30)]); gy=np.arange(240,900,30)+15; green=np.stack([np.interp(yy[:,0],gy,gr[:,c]) for c in range(3)],1)[:,None,:]
fall=np.clip(1-((-xs)/1500.0),.45,1)[None,:,None]  # further from the lamp
L=np.where((yy>yb(xs)[None,:])[:,:,None],green*fall+G,top[None,None,:]*fall+Wt)
b=np.clip(1-np.abs(yy-yb(xs)[None,:])/2.2,0,1)[:,:,None]; L=L*(1-.30*b); q=np.clip(1-np.abs(yy-yg(xs)[None,:])/2.4,0,1)[:,:,None]; L=L*(1-.42*q)
m=np.clip((np.arange(E)-X0)/60.0,0,1)[None,:,None]
# her hair and sleeve reach the edge below: there the picture itself must begin at once, and end softly in the dark wall
edge=a[:,:3].mean(1); d=np.abs(edge.mean(1)-green[:,0].mean(1))>9; d[:1150]=False; k=cv2.GaussianBlur(d.astype(np.float32)[:,None],(1,0),0,sigmaX=1,sigmaY=26) if False else cv2.GaussianBlur(np.repeat(d.astype(np.float32)[:,None],3,1),(0,0),24)[:,:1]
reach=np.exp(-np.maximum(-xs,0)/95.0)[None,:]*k; L=L*(1-reach[:,:,None])+np.array([7.5,7.0,7.6],np.float32)*reach[:,:,None]
out[:,:E]=L*(1-m)+out[:,:E]*m
# ---------- right: the pillar ends, and behind it the place where she takes people
c=cv2.imread('../out/car.png').astype(np.float32); c=cv2.GaussianBlur(cv2.resize(c,(int(1920*1.35),int(1080*1.35)),interpolation=cv2.INTER_AREA),(0,0),4.5); s=X0+W; rw=TW-s; r=c[:H,-rw-60:-60]; g_=r.mean(2,keepdims=True); r=(g_+(r-g_)*.55); r=r*np.clip(.15-.04*np.linspace(0,1,rw)[None,:,None],0,1)
pw=92; pil=np.repeat(a[:,-6:].mean(1,keepdims=True),pw,1); pil=cv2.GaussianBlur(pil,(0,0),1.2)+R.normal(0,1.2,(H,pw,1)).astype(np.float32); u=np.linspace(0,1,pw)[None,:,None]; sh=1-.88*(u*u*(3-2*u))**.8; bl=np.ones_like(sh)
on=((yy>178)&(yy<560)).astype(np.float32); on=cv2.GaussianBlur(np.repeat(on,3,1),(0,0),3)[:,:1,None]   # only the pillar has an edge there, ceiling and floor run on
z=np.arange(rw)[None,:,None]; run=np.repeat(a[:,-10:].mean(1,keepdims=True),rw,1); run=cv2.GaussianBlur(run,(0,0),9); t=np.clip(z/150.0,0,1); t=t*t*(3-2*t); dim=(1-t)**1.3; base=run*dim+r*np.clip(t*1.3-.3,0,1); N=base.copy(); N[:,:pw]=pil*sh*on*bl+(base[:,:pw])*(1-on*bl);  out[:,s:]=N
# a seam nobody sees
for x in(s,): 
    k=np.clip(1-np.abs(np.arange(TW)-x)/5.0,0,1)[None,:,None]; out=out*(1-k)+cv2.GaussianBlur(out,(0,0),2.2)*k
# the white lines on the floor run on for a while
for y0,k in((790.5,-.28),(849.5,.178)):
    ln=np.zeros((H,TW),np.float32); cv2.line(ln,(s*16,int(y0*16)),((s+190)*16,int((y0+190*k)*16)),1.0,7,cv2.LINE_AA,4); ln=cv2.GaussianBlur(ln,(0,0),1.1); fade=np.clip(1-(np.arange(TW)-s+4)/170.0,0,1)[None,:]*(np.arange(TW)>=s-1)[None,:]; c0=a[int(y0)-2:int(y0)+3,-12:-2].reshape(-1,3).mean(0); al=(ln*fade)[:,:,None]*.9; out=out*(1-al)+c0*al
xx=(np.arange(TW)[None,:]/TW-.54)*2; v=np.clip(1-.30*np.maximum(np.abs(xx)-.42,0)*1.7,0,1)[:,:,None]; out*=v
lift=np.clip(255*np.power(out/255*1.22,.94),0,255); cv2.imwrite('cg2.png',lift.astype(np.uint8))
