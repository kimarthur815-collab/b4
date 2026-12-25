# the folded letter as she holds it out, for the drawn scene: given.py -> out/given.webp
import numpy as np,cv2
from PIL import Image
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s); R=np.random.default_rng(3); W,H=512,704; S=2
o=np.asarray(Image.open('out/letter.png'),np.float32)/255; q=o[:H//2,W:]; q=cv2.resize(q,(W*S,H//2*S),interpolation=cv2.INTER_CUBIC); h,w=q.shape[:2]
gx,gy=cv2.Sobel(G(q[...,3],1.5),cv2.CV_32F,1,0,ksize=5),cv2.Sobel(G(q[...,3],1.5),cv2.CV_32F,0,1,ksize=5); sh=np.clip(1-(gx*.10+gy*.17),.72,1.22)[...,None]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); u,v=xx/w,yy/h
c=q[...,:1]*np.float32([1.10,1.075,1.03])*sh; k=np.clip(q[...,1:2]*1.05,0,1); c=c*(1-k*.93)+np.float32([.56,.10,.16])*k*.93; c=c*(1.05-.22*v-.10*u)[...,None]
# heavier with water at the lower corner
wet=np.clip(((u-.62)*1.2+(v-.55)*1.1)*2.2+.35*(G(R.random((h,w)).astype(np.float32),50)-.5)*18,0,1); wet=G(wet,8)[...,None]; c=c*(1-.24*wet*np.float32([1.05,1.0,.80]))
# drops that still stand on it
def drop(c,x,y,r):
    a=np.hypot((xx-x)/r,(yy-y)/(r*1.06)); m=np.clip((1-a)*r*.7,0,1)[...,None]; t=(yy-y)/r; body=c*(.80+.26*np.clip(t*.5+.5,0,1))[...,None]; e=np.exp(-((a-.90)/.10)**2)*np.clip(-t*.7+.5,0,1); body=body*(1-.42*e[...,None])+np.exp(-((a-.78)/.13)**2)[...,None]*np.clip(t,0,1)[...,None]*.30; s=np.clip(1.25-np.hypot((xx-x+r*.34)/(r*.20),(yy-y+r*.42)/(r*.15)),0,1)[...,None]; body=body*(1-s)+s; d=G((np.hypot((xx-x-r*.12)/r,(yy-y-r*.22)/r)<1).astype(np.float32),r*.16+.8)[...,None]; c=c*(1-.24*d*(1-m)); return c*(1-m)+np.clip(body,0,1)*m
for i in range(34): r=R.choice([5,8,12,19,27],p=[.34,.28,.2,.12,.06])*R.uniform(.8,1.2); c=drop(c,R.uniform(.05,.95)*w,R.uniform(.07,.93)*h,r)
c=np.clip(c,0,1)
# laid on the picture: turned a little, its corners not quite where they should be, the lower half looking out from under the upper one
P,Q=1240,900; src=np.float32([[0,0],[w,0],[w,h],[0,h]])
def lay(col,dst,edge=1.0):
    M=cv2.getPerspectiveTransform(src,np.float32(dst)); m=cv2.warpPerspective(np.ones((h,w),np.float32),M,(P,Q),flags=cv2.INTER_AREA); return cv2.warpPerspective(col,M,(P,Q),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE),cv2.GaussianBlur(m,(0,0),.8)
under,um=lay(c[::-1]*.80,[[120,176],[1064,86],[1130,742],[176,840]]); top,tm=lay(c,[[108,166],[1060,70],[1118,716],[160,818]])
A=np.zeros((Q,P),np.float32); C=np.zeros((Q,P,3),np.float32)
for col,m in((under,um),): C=C*(1-m[...,None])+col*m[...,None]; A=np.maximum(A,m)
s=G(np.roll(np.roll(tm,9,0),5,1),7)*.40; C=C*(1-s[...,None]*(1-tm[...,None])); C=C*(1-tm[...,None])+top*tm[...,None]; A=np.maximum(A,tm)
# drawn like everything else in this scene: flatter tones, a thin dark line round it
f=np.uint8(np.clip(C,0,1)*255); 
for _ in range(3): f=cv2.bilateralFilter(f,9,26,7)
C=C*.35+f/255*.65; ln=np.clip((cv2.dilate(A,np.ones((5,5)))-A)*1.0,0,1); ed=G(np.clip(np.abs(cv2.Laplacian(G(tm,1.2),cv2.CV_32F,ksize=3))*2.4,0,1),.8); C=C*(1-ed[...,None]*.62*np.float32([.9,.92,.85])); inA=np.clip(A,0,1)
o=np.dstack([np.clip(C/np.maximum(inA,1e-3)[...,None]*np.minimum(1,inA+.0)[...,None]*1.0,0,1)/np.maximum(np.minimum(1,inA),1e-3)[...,None]*1.0,inA]); o=np.clip(o,0,1); y0,y1,x0,x1=40,860,80,1160; o=o[y0:y1,x0:x1]; o=cv2.resize(o,(860,653),interpolation=cv2.INTER_AREA); Image.fromarray(np.uint8(o*255+.5),'RGBA').save('out/given.webp',quality=88,alpha_quality=95,method=6)
b=np.float32([.16,.19,.20]); cv2.imwrite('out/given.jpg',np.uint8((o[...,:3]*o[...,3:]+b*(1-o[...,3:]))*255)[:,:,::-1],[1,92])
