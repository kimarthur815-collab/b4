# the pictures are a little grainy, and their lines break into dashes. smoothed along each line, never across it
import cv2,numpy as np
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def flow(L,s=1.6):
    """which way the lines run at every point, and how sure that is"""
    x,y=cv2.Scharr(L,cv2.CV_32F,1,0),cv2.Scharr(L,cv2.CV_32F,0,1); a,b,c=G(x*x,s),G(x*y,s),G(y*y,s); d=np.sqrt((a-c)**2+4*b*b); t=.5*np.arctan2(2*b,a-c)+np.pi/2; return np.cos(t).astype(np.float32),np.sin(t).astype(np.float32),d/(a+c+1e-5)
def along(a,L,far=5,s=2.4,flowat=1.6):
    H,W=L.shape; tx,ty,co=flow(L,flowat); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); o=a.copy(); w=1.0
    for sg in(1,-1):
        px,py=xx.copy(),yy.copy(); vx,vy=tx*sg,ty*sg
        for i in range(1,far+1):
            px+=vx; py+=vy; u,v=cv2.remap(tx,px,py,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE),cv2.remap(ty,px,py,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE); k=np.where(u*vx+v*vy<0,-1,1).astype(np.float32); vx,vy=u*k,v*k
            g=float(np.exp(-i*i/(2*s*s))); o=o+g*cv2.remap(a,px,py,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); w+=g
    return o/w,co
def clean(F,al,k=1.0,grain=.022):
    """F: colours without the background"""
    F=F.astype(np.float32); e=np.clip((.97-al)/.25,0,1)[...,None]; F=F*(1-e)+F[...,:1]*np.array([1.0,.97,1.08],np.float32)*e # no trace of green at her edges
    lum=lambda c:c[...,0]*.30+c[...,1]*.59+c[...,2]*.11; f=cv2.bilateralFilter(F,7,grain,2.2); f=cv2.bilateralFilter(f,7,grain*.7,2.2); d=np.clip((G(lum(F),1.5)-.07)/.08,0,1)[...,None]; f=F*(1-d)+f*d; o=f # in the hair the fine lines stay
    for far,w in((6,2.8),(5,2.4)): q,co=along(o,np.clip(lum(o)*2.2,0,1),far,w); m=np.clip((co-.35)/.35,0,1)[...,None]*k; o=o*(1-m)+q*m
    # what the smoothing took from the edges is given back
    return np.clip(o+(o-G(o,1.3))*.55,0,1).astype(np.float32)
