# the picture without the thin wisps before the cheek and on the chest
import cv2,numpy as np
a=cv2.imread('tint.png'); L=cv2.cvtColor(a,cv2.COLOR_BGR2LAB)[...,0].astype(float)*100/255; H,W=L.shape
m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array([(465,176),(478,176),(480,268),(476,300),(478,384),(440,384),(434,340),(430,318),(448,292),(463,268)],np.int32)],255)
sm=cv2.GaussianBlur(cv2.medianBlur(L.astype(np.float32),5),(0,0),3); base=cv2.morphologyEx(L.astype(np.float32),cv2.MORPH_CLOSE,np.ones((15,15))); thr=np.where(np.mgrid[0:H,0:W][0]>366,16,5); w=(m>0)&(base-L>thr); w=cv2.dilate(w.astype(np.uint8)*255,np.ones((3,3))); w[m==0]=0
o=a.copy(); ys=np.arange(H)
# on the neck and the chest what lies to the right of a wisp and to the left of it is drawn across, row by row; on the cheek only the skin's side counts
for y in range(176,384):
    x=np.where(w[y]>0)[0]
    if not len(x): continue
    x0,x1=x.min()-1,x.max()+1; R=a[y-1:y+2,x1:x1+4].reshape(-1,3).mean(0); l=a[y-1:y+2,x0-3:x0+1].reshape(-1,3).mean(0) if y>322 else R; q=np.arange(x0+1,x1); t=((q-x0)/(x1-x0))[:,None]; o[y,q]=(l*(1-t)+R*t)
b=cv2.GaussianBlur(o,(0,0),sigmaX=2.4,sigmaY=6); k=cv2.GaussianBlur((w>0).astype(np.float32),(0,0),1.6)[...,None]; o=(o*(1-k)+b*k); rng=np.random.default_rng(3); o=np.clip(o+rng.normal(0,1.1,(H,W,1))*k,0,255).astype(np.uint8)
# on the lace only the dark threads themselves
m2=np.zeros((H,W),np.uint8); cv2.fillPoly(m2,[np.array([(436,376),(486,376),(486,446),(428,446)],np.int32)],255); cl=cv2.morphologyEx(L.astype(np.float32),cv2.MORPH_CLOSE,np.ones((11,11))); w2=((m2>0)&(cl-L>7)&(L<80)).astype(np.uint8)*255; w2=cv2.dilate(w2,np.ones((2,2))); o=cv2.inpaint(o,w2,3,cv2.INPAINT_TELEA); cv2.imwrite('clean.png',o); f=lambda q:cv2.resize(q[150:420,400:640],None,fx=3.2,fy=3.2,interpolation=cv2.INTER_CUBIC); cv2.imwrite('clean.jpg',np.hstack([f(a),f(cv2.cvtColor(w,cv2.COLOR_GRAY2BGR)),f(o)]))
