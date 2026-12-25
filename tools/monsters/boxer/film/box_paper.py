# what the paper says is printed by hand: ink on that page, under that lamp, seen from that side
import cv2,numpy as np; from PIL import Image,ImageDraw,ImageFont; from card import face
W='/home/claude/work/box_film/'; a=cv2.imread(W+'box2.jpg',0).astype(np.float32); H,Wd=a.shape; rng=np.random.default_rng(2)
def line(t,size,sp=.98):
    F=[ImageFont.truetype(face(c),size) if c!=' ' else None for c in t]; w=[f.getlength(c)*sp if f else size*.26 for f,c in zip(F,t)]; im=Image.new('L',(int(sum(w))+8,int(size*1.24)),0); d=ImageDraw.Draw(im); x=4
    for f,c,q in zip(F,t,w):
        if f: d.text((x+q/2,im.height/2),c,font=f,fill=255,anchor='mm')
        x+=q
    return np.asarray(im,np.float32)/255
def bold(m,k): return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
def onto(m,q):
    h,w=m.shape; M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(q)); return cv2.warpPerspective(m,M,(Wd,H),flags=cv2.INTER_AREA)
# the page: from its upper left corner, along its upper edge, down its left edge
TL,TR,BL=np.array([352.,268]),np.array([1150.,362]),np.array([330.,352]); ex=(TR-TL)/np.linalg.norm(TR-TL); dn=(BL-TL)/np.linalg.norm(BL-TL)
def at(x,y,w,h): o=TL+ex*x+dn*y; return [o,o+ex*w,o+ex*w+dn*h,o+dn*h]
ink=np.zeros_like(a); big=bold(line('돈으로 산 승리',300),9); r=big.shape[1]/big.shape[0]; h=80; w_=h*r*1.24; ink=np.maximum(ink,onto(big,at(4,3,w_,h))); x=w_+32
for i,t in enumerate(('챔피언, 상대 선수에게','뒷돈 건넨 정황 드러나')): m=bold(line(t,120),3); ink=np.maximum(ink,onto(m,at(x,7+i*36,33*m.shape[1]/m.shape[0]*.98,33)))
# who wrote it: something has run over the name
m=line('흥혼훈',120); m=cv2.blur(cv2.GaussianBlur(m,(0,0),5),(61,9))*1.5; ink=np.maximum(ink,np.clip(onto(np.pad(m,20),at(14,606,92,44)),0,1)*.80); m=bold(line('기자',120),3); ink=np.maximum(ink,onto(m,at(104,612,34*m.shape[1]/m.shape[0]*.95,34)))
ink=cv2.GaussianBlur(ink,(0,0),.7); n=cv2.GaussianBlur(rng.random(a.shape).astype(np.float32),(0,0),.8); n=(n-n.mean())/n.std(); ink=np.clip(ink*(.90+.10*n),0,1); b=a*(1-.86*ink)
cv2.imwrite('/tmp/paper0.jpg',b); cv2.imwrite('/tmp/paper1.jpg',cv2.resize(b[600:1000,100:640],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)); np.save('/tmp/paper.npy',b)
