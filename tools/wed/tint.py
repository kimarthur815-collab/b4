# gives the grey picture of the bride the little colour that skin and lips have; lace and hair stay as they are
import cv2,numpy as np
a=cv2.imread('in.png')[:,:,:3]; L=cv2.cvtColor(a.astype(np.float32)/255,cv2.COLOR_BGR2LAB); l=L[...,0]; H,W=l.shape
ss=lambda x,p,q:np.clip((x-p)/(q-p),0,1)**2*(3-2*np.clip((x-p)/(q-p),0,1))
def poly(P,b): m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.array(P,np.int32)],1.0,cv2.LINE_AA); return cv2.GaussianBlur(m,(0,0),b)
face=poly([(470,102),(510,95),(546,102),(554,200),(548,250),(580,315),(612,322),(604,345),(598,386),(560,396),(520,386),(470,392),(446,388),(432,362),(420,340),(418,322),(440,314),(478,262),(466,200)],3)
hands=np.maximum(poly([(250,682),(214,684),(150,735),(150,790),(230,790),(262,700)],1.5),poly([(776,684),(812,684),(880,740),(880,795),(796,790),(764,704)],1.5))
sleeve=np.maximum(poly([(352,318),(404,318),(428,360),(400,440),(388,520),(345,600),(262,698),(214,684),(280,560),(325,440),(336,350)],2),poly([(666,318),(614,318),(596,360),(626,440),(640,520),(690,600),(764,700),(814,686),(745,560),(698,440),(684,350)],2))
ff=np.zeros((H+2,W+2),np.uint8); g8=cv2.GaussianBlur(a,(0,0),1.0)
for p in [(5,5),(W-5,5),(5,1000),(W-5,1000)]: cv2.floodFill(g8.copy(),ff,p,0,(2,)*3,(2,)*3,4|(255<<8)|cv2.FLOODFILL_MASK_ONLY)
bg=ff[1:-1,1:-1]>0; bg=cv2.morphologyEx(bg.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3)))>0; cv2.imwrite('bg.png',bg.astype(np.uint8)*255); sat=ss(l,26,46)
top=cv2.dilate(l,np.ones((17,17))); gap=ss(top-l,3,13)*(1-ss(l,86,92))
# the lace of the neckline lies on the skin: only what is smooth and not white is skin there
soft=cv2.GaussianBlur(np.abs(l-cv2.GaussianBlur(l,(0,0),2.2)),(0,0),2.5); yy=np.mgrid[0:H,0:W][0]
lace=np.where(yy>318,ss(soft,1.0,2.4),0)
k=np.maximum(face*sat*(1-ss(l,84,92)*(yy>318)),np.maximum(hands*sat,sleeve*gap*sat*.55))
edge=cv2.erode((~bg).astype(np.float32),np.ones((3,3))); k*=np.where(hands+sleeve>.02,cv2.GaussianBlur((~bg).astype(np.float32),(0,0),.7),1)
A=4.0+1.4*(1-ss(l,55,92)); B=5.0+1.0*(1-ss(l,55,92))
# cheeks, tip of the nose, knuckles: a breath more
warm=lambda x,y,rx,ry:np.exp(-(((np.mgrid[0:H,0:W][1]-x)/rx)**2+((yy-y)/ry)**2))
w=warm(486,205,15,11)+warm(535,205,14,11)+.5*warm(511,196,9,7); A=A+w*3.2; B=B+w*.6
L[...,1]=L[...,1]*(1-k)+A*k; L[...,2]=L[...,2]*(1-k)+B*k
lips=poly([(488,222),(500,218),(510,220),(520,217),(532,222),(521,231),(510,233),(499,231)],1.1); L[...,1]=L[...,1]*(1-lips)+17*lips; L[...,2]=L[...,2]*(1-lips)+7*lips; L[...,0]-=lips*1.5
L[...,0]-=k*1.5
o=np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2BGR)*255,0,255).astype(np.uint8); cv2.imwrite('tint.png',o)
c=np.hstack([a[60:800,100:930],o[60:800,100:930]]); cv2.imwrite('cmp.jpg',c); f=lambda q:cv2.resize(q[60:340,400:640],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); cv2.imwrite('cmpf.jpg',np.hstack([f(a),f(o)]))
