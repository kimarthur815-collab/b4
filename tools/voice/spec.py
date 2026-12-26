# spec.py out.jpg files... : pictures of sounds, one below the other
import sys,numpy as np,soundfile as sf,cv2,librosa
V=[]
for f in sys.argv[2:]:
    x,sr=sf.read(f); x=x if x.ndim==1 else x.mean(1); x=x/abs(x).max(); S=np.abs(librosa.stft(x,n_fft=1024,hop_length=int(sr*.008))); d=20*np.log10(S/S.max()+1e-5); d=((d+78)/78).clip(0,1); n=int(7000/(sr/2)*d.shape[0]); d=d[:n][::-1]; a=cv2.applyColorMap((d*255).astype(np.uint8),cv2.COLORMAP_INFERNO); W=int(len(x)/sr*110); a=cv2.resize(a,(W,230),interpolation=cv2.INTER_AREA); w=np.zeros((60,W,3),np.uint8); m=len(x)//W; e=abs(x[:m*W].reshape(W,m)).max(1)
    for i in range(W): w[int(30-28*e[i]):int(31+28*e[i]),i]=(120,220,140)
    a=np.vstack([a,w]); cv2.putText(a,f,(6,16),0,.5,(255,255,255),1,cv2.LINE_AA)
    for s in range(1,int(len(x)/sr)+1): a[225:232,min(W-1,int(s*110))]=255
    V.append(a)
W=max(v.shape[1] for v in V); cv2.imwrite(sys.argv[1],np.vstack([np.pad(v,((0,6),(0,W-v.shape[1]),(0,0))) for v in V]),[1,90])
