# the street with its lights out, and the car park painted with the same brush: bg2.jpg -> off.jpg, car.png -> car2.jpg
import sys; sys.path.insert(0,'.')
import cv2,numpy as np
from paint import brush,flow
b=cv2.imread('out/bg2.jpg').astype(np.float32)/255; Y=b.max(2); s=cv2.GaussianBlur(Y,(0,0),3); k=np.clip(.20/(s+.16),0,1)[:,:,None]; o=b*k; g=o.mean(2,keepdims=True); o=g+(o-g)*.42; o=np.clip(o*np.array([1.20,.98,.80],np.float32)*1.02,0,1)
# one light stays on: the green one, down there
hsv=cv2.cvtColor((b*255).astype(np.uint8),cv2.COLOR_BGR2HSV); m=((hsv[:,:,0]>62)&(hsv[:,:,0]<92)&(hsv[:,:,1]>90)&(hsv[:,:,2]>70)).astype(np.float32); m[:,330:]=0; m[:480]=0; m=np.clip(cv2.GaussianBlur(m,(0,0),7)*1.3,0,1)[:,:,None]; o=o*(1-m)+b*m; cv2.imwrite('out/off.jpg',np.clip(255*np.power(o,.80),0,255).astype(np.uint8),[1,95])
a=cv2.imread('out/car.png')[:,:,::-1].astype(np.float32)/255; h,w=a.shape[:2]; f=w/1920; I=cv2.GaussianBlur(a,(0,0),1.0); A,an=flow(I,3.2*f); B=brush(I,A,an,7.5*f+1); A,an=flow(B,2.4*f); C=brush(B,A,an,4.2*f+1); d=cv2.GaussianBlur(np.abs(I-cv2.GaussianBlur(I,(0,0),2.2*f)).mean(2),(0,0),3*f); m=np.clip(d*16,0,1)[:,:,None]*.45; I=C*(1-m)+(C*.35+I*.65)*m
Y=I.mean(2,keepdims=True); T=np.clip(Y*1.6,0,1); I=I*(np.array([.86,1.0,1.12],np.float32)*(1-T)+np.array([.98,1.02,.94],np.float32)*T); I=Y+(I-Y)*1.12; J=cv2.GaussianBlur(I,(0,0),3.2*f); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); q=np.clip(np.abs((xx/w-.5)*1.4)+.35,0,1)[:,:,None]; I=I*(1-q*.75)+J*q*.75; cv2.imwrite('out/car2.jpg',np.clip(I*255*.92,0,255).astype(np.uint8)[:,:,::-1],[1,94])
