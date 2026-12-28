# sheet.py out.jpg id… : how each of them goes over time (log frequency upwards, loudness below)
import sys,subprocess,numpy as np,cv2,json
J=json.load(open('meta.json')); R=[]
for i in sys.argv[2:]:
    x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f'{i}.mp3','-ac','1','-ar','32000','-f','f32le','-'],capture_output=True).stdout,np.float32); n=1024; h=max(160,len(x)//1100); w=np.hanning(n); X=np.array([np.abs(np.fft.rfft(x[k:k+n]*w)) for k in range(0,max(1,len(x)-n),h)]).T; f=np.fft.rfftfreq(n,1/32000); fy=np.geomspace(50,15000,170); S=np.array([X[np.argmin(abs(f-v))] for v in fy])[::-1]; D=20*np.log10(S+1e-4); D=np.clip((D+30)/65,0,1); W=1100; im=cv2.applyColorMap((cv2.resize(D.astype(np.float32),(W,170))*255).astype(np.uint8),cv2.COLORMAP_INFERNO); e=np.array([np.sqrt((x[k:k+h]**2).mean()) for k in range(0,max(1,len(x)-n),h)]); e=cv2.resize(e[None].astype(np.float32),(W,1))[0]; b=np.zeros((46,W,3),np.uint8); m=max(e.max(),1e-6)
    for q in range(W): cv2.line(b,(q,45),(q,45-int(44*e[q]/m)),(120,220,120),1)
    sec=len(x)/32000; o=np.vstack([im,b]); st=1 if sec<14 else 2
    for s in range(0,int(sec)+1,st): p=int(s/sec*W); cv2.line(o,(p,0),(p,215),(90,90,90),1); cv2.putText(o,str(s),(p+2,212),0,.42,(255,255,255),1)
    cv2.putText(o,f"{i} {J[i]['title'][:70].encode('ascii','ignore').decode()} {sec:.1f}s rms{np.sqrt((x**2).mean()):.3f} pk{abs(x).max():.2f}",(6,16),0,.5,(255,255,255),1); R.append(o)
cv2.imwrite(sys.argv[1],np.vstack(R),[1,80])
