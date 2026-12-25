# the pictures of the first screen, from what the game drew: light spills a little, everything small enough for a phone
import cv2,numpy as np,os,sys
from PIL import Image
S='shots/'; O='ui/'; W,H=2048,1152; k=W/2400
lin=lambda i: np.power(i.astype('f4')/255,2.2); srgb=lambda a: np.power(np.clip(a,0,1),1/2.2)
def bloom(a,amt):
    s=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA); l=s.max(2,keepdims=True); b=s*np.clip((l-.55)/.45,0,1); g=sum(w*cv2.GaussianBlur(b,(0,0),r) for r,w in ((3,.40),(11,.34),(34,.26))); return a+amt*cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)
def grade(a,sat=.90,gain=1.,black=0.): l=(a*np.float32([.07,.72,.21])).sum(2,keepdims=True); a=l+(a-l)*sat; return np.clip(a*gain-black,0,None)
rd=lambda n: cv2.resize(cv2.imread(S+n),(W,H),interpolation=cv2.INTER_AREA)
def save(a,n,q): i=(srgb(a)*255+np.random.default_rng(1).random(a.shape)-.5).round().clip(0,255).astype('u1') if a.dtype!=np.uint8 else a; Image.fromarray(i[...,::-1]).save(O+n,'WEBP',quality=q,method=6); print(n,os.path.getsize(O+n)//1024,'KB'); return i
on=np.power(grade(bloom(lin(rd('F_on.png')),.30),.90,.92),1.12); off=grade(bloom(lin(rd('F_off.png')),.40),.92); man=grade(bloom(lin(rd('F_man.png')),.40),.92)
a=save(on,'on.webp',90); b=save(off,'off.webp',90)
# depth: how near, 0 .. 1 for 1/z of 0 .. .45; the near things a little fatter, so that their edges travel with them
d=cv2.imread(S+'F_depth.png'); z=(d[...,2].astype('f4')*256+d[...,1])/65535/.45; z=cv2.dilate(z,np.ones((7,7))); z=cv2.resize(z,(480,270),interpolation=cv2.INTER_AREA); z=cv2.GaussianBlur(z,(0,0),.8)
# what changes in the picture: the floor above the door (five states) and somebody who is only there in the dark
bits=np.zeros((512,512,3),'u1'); L=[1020,508,120,80]; lw,lh=120,80
for n in range(5): f=grade(lin(cv2.imread(f'{S}F_l{n}.png')),1.0); bits[n*lh:(n+1)*lh,0:lw]=(srgb(f)*255).round()
M=[684,640,212,452]; mw,mh=212,452; full=cv2.resize(srgb(man),(2400,1350),interpolation=cv2.INTER_CUBIC); bits[0:mh,128:128+mw]=(full[M[1]:M[1]+mh,M[0]:M[0]+mw]*255).round().clip(0,255)
Image.fromarray(bits[...,::-1]).save(O+'bits.webp','WEBP',quality=92,method=6); print('bits',os.path.getsize(O+'bits.webp')//1024,'KB')
Image.fromarray((z*255).clip(0,255).round().astype('u1')).save(O+'depth.webp','WEBP',lossless=True,method=6); print('depth',os.path.getsize(O+'depth.webp')//1024,'KB')
print('led',[v/ (2400 if i%2==0 else 1350) for i,v in enumerate(L)],'man',[v/(2400 if i%2==0 else 1350) for i,v in enumerate(M)])
cv2.imwrite(S+'G_on.jpg',a); cv2.imwrite(S+'G_off.jpg',b)
