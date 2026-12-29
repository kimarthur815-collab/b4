# the same picture as in cg.py, she alone, for the street with its lights out. the picture with the black eyes and the smile is the same drawing on green: her hair and her outline are taken from there, everything inside them stays as it is in this one
import cv2,numpy as np
from PIL import Image
from key import file,key
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
g=cv2.imread(file('ghost'))[:,:,:3][:,:,::-1].astype(np.float32)/255; F,al,_=key('odd'); H,W=al.shape; F=F.astype(np.float32); al=al.astype(np.float32)
F=np.minimum(F,F[:,:,:1]*np.array([1.0,1.02,1.12],np.float32)+.004)   # no trace of green
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); lum=lambda c:c@np.array([.30,.59,.11],np.float32)
def flat(l): m=G(l,12); s=np.sqrt(G((l-m)**2,12)); return np.clip(110+38*(l-m)/(s+.012),0,255).astype(np.uint8)
# where every point of the one lies in the other: first as a whole, then piece by piece, and only where there is a line to go by
A=np.float32([[1,0,0],[0,1,0]]); S=(cv2.erode((al>.99).astype(np.uint8),np.ones((13,13)))*255); P,Q=flat(lum(g)),flat(lum(F)*al); _,A=cv2.findTransformECC(cv2.GaussianBlur(P,(0,0),2),cv2.GaussianBlur(Q,(0,0),2),A,cv2.MOTION_AFFINE,(3,300,1e-6),S,5)
mx,my=A[0,0]*xx+A[0,1]*yy+A[0,2],A[1,0]*xx+A[1,1]*yy+A[1,2]; R=lambda a,i=cv2.INTER_CUBIC:cv2.remap(a,mx.astype(np.float32),my.astype(np.float32),i,borderMode=cv2.BORDER_REPLICATE)
for s in(30,18,12):
    q=flat(lum(R(F))*R(al,cv2.INTER_LINEAR)); D=cv2.DISOpticalFlow_create(2); D.setFinestScale(0); f=D.calc(P,q,None); b=D.calc(q,P,None); bk=np.stack([cv2.remap(b[:,:,i],xx+f[:,:,0],yy+f[:,:,1],1) for i in(0,1)],2); ok=np.exp(-((f+bk)**2).sum(2)/2)*np.exp(-(f**2).sum(2)/60); gx,gy=cv2.Sobel(P,cv2.CV_32F,1,0),cv2.Sobel(P,cv2.CV_32F,0,1); w=ok*np.clip(np.hypot(gx,gy)/200,0,1)*(R(al,1)>.3); k=G(w,s)+2e-3; f=np.stack([G(f[:,:,i]*w,s)/k for i in(0,1)],2); mx,my=[cv2.remap(m.astype(np.float32),xx+f[:,:,0],yy+f[:,:,1],1,borderMode=cv2.BORDER_REPLICATE) for m in(mx,my)]
f,a=np.clip(R(F),0,1),np.clip(R(al,cv2.INTER_LINEAR),0,1)
# the light on her is another one there
solid=cv2.erode((a>.985).astype(np.uint8),np.ones((3,3))); core=cv2.erode(solid,cv2.getStructuringElement(2,(11,11))).astype(np.float32); s=26; gain=np.stack([(G(g[:,:,c]*core,s)+3e-4)/(G(f[:,:,c]*core,s)+3e-4) for c in range(3)],2); gain=np.clip(gain,.4,2.2); f=np.clip(f*gain,0,1)
# single hairs came off the green with a light seam. they are as dark and as grey as the hair they grow from
l=lum(np.clip(cv2.medianBlur(f,5),0,1)); h=np.clip((.13-lum(G(f*a[...,None],3)/np.maximum(G(a,3),.05)[...,None]))/.05,0,1)[...,None]; f=f*(1-h)+np.minimum(l[...,None]*np.array([1.02,.97,1.06],np.float32),f.max(2,keepdims=True)*1.05)*h
m=np.clip(G(core,2.2)*1.6-.3,0,1)[...,None]; o=f*(1-m)+g*m
# below, her hair and one sleeve run out of the picture on the left: there she ends softly
a=a*np.clip(xx/70,0,1)**1.5
# as bright as in the car park, but it is night here, and blue
o=np.power(np.clip(o*1.32,0,1),.94)*np.array([.90,.96,1.12],np.float32)
Image.fromarray((np.clip(np.dstack([o,a]),0,1)*255+.5).astype(np.uint8),'RGBA').save('../out/cut.webp',quality=86,alpha_quality=95,method=6)
