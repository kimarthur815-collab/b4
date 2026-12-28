# a picture of a sound: spec.py in.wav out.png [t0 t1]
import sys,numpy as np,soundfile as sf,cv2,scipy.signal as S
x,r=sf.read(sys.argv[1]); x=x if x.ndim==1 else x.mean(1); a,b=(float(sys.argv[3]),float(sys.argv[4])) if len(sys.argv)>4 else (0,len(x)/r); x=x[int(a*r):int(b*r)]; f,t,Z=S.stft(x,r,nperseg=4096,noverlap=4096-1024); L=20*np.log10(np.abs(Z)+1e-6); F=np.geomspace(50,12000,520); K=np.clip(np.searchsorted(f,F),0,len(f)-1); I=np.clip((L[K]+95)/75,0,1)[::-1]; I=cv2.resize((I*255).astype(np.uint8),(1500,520),interpolation=cv2.INTER_AREA); I=cv2.applyColorMap(I,cv2.COLORMAP_MAGMA)
for q in (100,200,440,880,1760,5000): y=520-int(np.log(q/50)/np.log(240)*520); cv2.putText(I,str(q),(2,y),0,.4,(255,255,255),1)
cv2.imwrite(sys.argv[2],I)
