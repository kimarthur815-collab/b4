# the two renderings become one picture that is finest in the middle: pack.py out.webp quality
import sys,cv2,numpy as np,math; sys.path.insert(0,'/home/claude/work/out3'); from view import load,haze,tone
W,H,SX,SZ=1536,1216,1.8,1.55; TX,TZ=math.tan(math.radians(56)),math.tan(math.radians(56))*1700/2200; K=3
A,zA=load('/tmp/rA.exr'); B,zB=load('/tmp/rB.exr')
def grade(c,z,fov,pitch):
    h,w=c.shape[:2]; f=math.tan(math.radians(fov/2)); x=((np.arange(w)+.5)/w*2-1)*f; y=(1-(np.arange(h)+.5)/h*2)*f*h/w; x,y=np.meshgrid(x.astype('f4'),y.astype('f4')); p=math.radians(pitch); fw=math.cos(p)-y*math.sin(p); up=math.sin(p)+y*math.cos(p); el=np.arctan2(up,np.sqrt(fw*fw+x*x)); az=np.arctan2(x,fw)
    g=np.exp(-np.maximum(el,0)/.16)*np.exp(-(az/.62)**2); c=haze(c,z,360.,np.clip(g,0,1)*.8); sky=(z>900)[...,None]; c=c+sky*(g[...,None]*np.array([.36,.19,.08],'f4')); c=c*np.where(sky,1.12,1.42)
    b=np.maximum(c-.95,0); b=np.minimum(b,14); r=w/(2*f); c=np.minimum(c,1.25)+cv2.GaussianBlur(b,(0,0),r*.010)*.10+cv2.GaussianBlur(b,(0,0),r*.045)*.10; return c
A=grade(A,zA,112,0); B=grade(B,zB,44,8)
u=((np.arange(W*K)+.5)/(W*K)*2-1).astype('f4'); v=(1-(np.arange(H*K)+.5)/(H*K)*2).astype('f4'); inv=lambda g,s:g/((1+s)-s*abs(g)); tx,tz=np.meshgrid(np.clip(inv(u,SX),-.984,.984)*TX,np.clip(inv(v,SZ),-.995,.995)*TZ)
a=cv2.remap(A,(tx/TX*.5+.5)*A.shape[1]-.5,(.5-tz/TZ*.5)*A.shape[0]-.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
p=math.radians(8); f=math.cos(p)+tz*math.sin(p); X=tx/f/math.tan(math.radians(22)); Y=(tz*math.cos(p)-math.sin(p))/f/math.tan(math.radians(22))*1300/1100; b=cv2.remap(B,(X*.5+.5)*1300-.5,(.5-Y*.5)*1100-.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
m=np.clip((1-np.maximum(abs(X),abs(Y)))/.10,0,1); m=(m*m*(3-2*m))[...,None]; c=a*(1-m)+b*m; c=cv2.resize(np.maximum(c,0),(W,H),interpolation=cv2.INTER_AREA); l=cv2.GaussianBlur(c,(0,0),1.1); c=np.maximum(c+(c-l)*.35,0)
o=(np.sqrt(np.clip(c/1.25,0,1))*255).round().astype('u1')[...,::-1]; cv2.imwrite(sys.argv[1],o,[cv2.IMWRITE_WEBP_QUALITY,int(sys.argv[2])]); cv2.imwrite('/tmp/outm.jpg',o,[1,92]); import os; print(os.path.getsize(sys.argv[1]),c.mean((0,1)),np.percentile(c,[50,95,99.5]))
