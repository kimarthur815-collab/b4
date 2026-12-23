# damp office carpet, 2.025 m square: the scan is brought down to real tuft size (about 1 cm) and re-laid in random pieces so that no repeat shows
import cv2,numpy as np
rg=np.random.default_rng(21); S=2048; lin=lambda i:(i.astype('f4')/255)**2.2
c=lin(cv2.imread('tx/dirty_carpet_Diffuse_2k.jpg')); ao=cv2.imread('tx/dirty_carpet_AO_2k.jpg',0).astype('f4')/255; n=cv2.imread('tx/dirty_carpet_nor_gl_2k.jpg').astype('f4')
l=c@np.array([.1,.6,.3],'f4'); lo=cv2.GaussianBlur(np.tile(l,(3,3)),(0,0),70)[S:2*S,S:2*S]; l=l/lo; l=np.clip(l/l.mean(),0,2.0)**.62*(.35+.65*ao); T=576
src=np.dstack([cv2.resize(l,(T,T),interpolation=cv2.INTER_AREA),cv2.resize(n,(T,T),interpolation=cv2.INTER_AREA)]).astype('f4'); src=np.tile(src,(2,2,1)); src=np.tile(src,(2,2,1))[:2*T+S,:2*T+S] if S+2*T<=4*T else np.tile(src,(3,3,1))
out=np.tile(src[:T,:T],(5,5,1))[:S,:S].copy()
for k in range(420):
    w=int(rg.integers(150,330)); y,x=rg.integers(0,T,2); P=src[y:y+w,x:x+w]; m=np.zeros((w,w),'f4'); q=rg.integers(5,9); an=np.sort(rg.random(q))*6.283; r=w*.5*(.62+.26*rg.random(q)); cv2.fillPoly(m,[np.stack([w/2+r*np.cos(an),w/2+r*np.sin(an)],1).astype('i4')],1.); m=cv2.GaussianBlur(m,(0,0),3.)[...,None]; Y,X=rg.integers(0,S,2); yy=(np.arange(w)+Y)%S; xx=(np.arange(w)+X)%S; g=1+rg.normal(0,.05); Q=P.copy(); Q[...,0]*=g; out[np.ix_(yy,xx)]=out[np.ix_(yy,xx)]*(1-m)+Q*m
a=out[...,0]; f=cv2.GaussianBlur(rg.normal(0,1,(S,S)).astype('f4'),(0,0),.8); a=a/a.mean()*(1+f*.09); x=np.repeat(a[...,None],3,2); x=x/x.mean(); cv2.imwrite('t/c8.png',(np.sqrt(np.clip(x/2.6,0,1))*255).round().astype('u1')); nn=cv2.resize(out[...,1:],(1024,1024),interpolation=cv2.INTER_AREA); nn[...,0]=245; cv2.imwrite('t/n8.png',nn.clip(0,255).round().astype('u1')); cv2.imwrite('v3.jpg',np.hstack([cv2.imread('t/c8.png')[:900,:900],cv2.resize(cv2.imread('t/c8.png'),(900,900),interpolation=cv2.INTER_AREA)]))
