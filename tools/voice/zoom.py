# zoom.py out.jpg file:from:to ... : waveform and fine spectrogram with a line every 20 ms
import sys,numpy as np,soundfile as sf,librosa,cv2
R=[]
for q in sys.argv[2:]:
    f,a,b=q.split(':'); a=float(a); b=float(b); x,sr=sf.read(f); s=x[int(a*sr):int(b*sr)]; S=librosa.amplitude_to_db(np.abs(librosa.stft(s,n_fft=512,hop_length=48,win_length=320)),ref=np.max)[:170]; W=1800; g=cv2.resize(((S[::-1]+65)/65*255).clip(0,255).astype(np.uint8),(W,230)); g=cv2.applyColorMap(g,cv2.COLORMAP_INFERNO); w=np.zeros((90,W,3),np.uint8); z=s/np.abs(s).max()
    for i in range(W): t=z[int(i/W*len(z)):int((i+1)/W*len(z))+1]; cv2.line(w,(i,int(45-t.max()*43)),(i,int(45-t.min()*43)),(200,220,120),1)
    g=np.vstack([g,w]); 
    for k in range(int(np.ceil(a/.02)),int(b/.02)+1): X=int((k*.02-a)/(b-a)*W); big=k%5==0; cv2.line(g,(X,0 if big else 215),(X,319),(110,200,110) if big else (70,110,70),1); (big or (b-a)<1.0) and cv2.putText(g,f'{k*.02:.2f}',(X+2,316),0,.36,(255,255,255),1)
    cv2.putText(g,f,(4,14),0,.5,(255,255,255),1); R.append(g)
cv2.imwrite(sys.argv[1],np.vstack(R),[1,90])
