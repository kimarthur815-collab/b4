# look.py who out.jpg [from to] : how loud it is over time, what is in it, and where the words are
import sys,json,numpy as np,soundfile as sf,cv2
w,out=sys.argv[1:3]; x,r=sf.read(f'out/{w}.wav',dtype='f4'); F=np.load(f'/tmp/F_{w}.npy'); J=json.load(open(f'out/{w}.json')); a,b=(float(sys.argv[3]),float(sys.argv[4])) if len(sys.argv)>4 else (0,len(x)/r); s=slice(int(a*r),int(b*r)); W=1500; R=[]
for nm,y in (('all',x[s]),('besides',F[s])):
    y=y.mean(1); n=2048; h=max(256,len(y)//W); X=np.array([np.abs(np.fft.rfft(y[k:k+n]*np.hanning(n))) for k in range(0,max(1,len(y)-n),h)]).T; f=np.fft.rfftfreq(n,1/r); fy=np.geomspace(40,16000,190); S=np.array([X[np.argmin(abs(f-v))] for v in fy])[::-1]; D=np.clip((20*np.log10(S+1e-5)+35)/75,0,1); im=cv2.applyColorMap((cv2.resize(D.astype(np.float32),(W,190))*255).astype(np.uint8),cv2.COLORMAP_INFERNO)
    e=np.array([20*np.log10(np.sqrt((y[k:k+int(.1*r)]**2).mean())+1e-6) for k in range(0,len(y)-int(.1*r),int(.05*r))]); q=cv2.resize(e[None].astype(np.float32),(W,1))[0]; g=np.zeros((90,W,3),np.uint8)
    for d in (-10,-20,-30,-40,-50): cv2.line(g,(0,int(-d*1.6)),(W,int(-d*1.6)),(60,60,60),1); cv2.putText(g,str(d),(2,int(-d*1.6)-2),0,.35,(140,140,140),1)
    for i in range(1,W): cv2.line(g,(i-1,int(np.clip(-q[i-1]*1.6,0,89))),(i,int(np.clip(-q[i]*1.6,0,89))),(120,230,120),1)
    cv2.putText(im,nm,(6,16),0,.5,(255,255,255),1); R+=[im,g]
o=np.vstack(R); k=W/(b-a)
for t in range(int(a),int(b)+1,2): cv2.line(o,(int((t-a)*k),0),(int((t-a)*k),len(o)),(70,70,70),1); cv2.putText(o,str(t),(int((t-a)*k)+2,len(o)-4),0,.4,(255,255,255),1)
for q in J['say']: cv2.line(o,(int((q[0]-a)*k),188),(int((q[1]-a)*k),188),(255,200,80),3)
for t in J['at']: cv2.line(o,(int((t-a)*k),0),(int((t-a)*k),len(o)),(80,80,255),1)
cv2.imwrite(out,o,[1,85])
