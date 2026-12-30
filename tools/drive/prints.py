# the hands that stay on the windscreen, put below the dials into the same picture: prints.py m/d . they are the ones that are found in the elevator (m/d/card/hands.webp)
import sys,cv2,numpy as np
D=sys.argv[1]; d=cv2.imread(D+'/cab/dials.webp'); K=216; d=d[:K]; W=d.shape[1]; h=cv2.imread(D+'/card/hands.webp',-1)[...,3].astype(np.float32)/255; out=np.zeros((K+256,W,3),np.uint8); out[:K]=d
for n in (0,1):
    a=cv2.resize(h[:,n*300:n*300+300],(183,256),interpolation=cv2.INTER_AREA); e=np.minimum.outer(np.minimum(np.arange(256),255-np.arange(256)),np.ones(183)*99); e=np.minimum(e,np.minimum(np.arange(183),182-np.arange(183))[None]); a=a*np.clip((e-1)/5,0,1); out[K:,n*190:n*190+183]=(np.clip(a,0,1)*255+.5).astype(np.uint8)[...,None]
cv2.imwrite(D+'/cab/dials.webp',out,[cv2.IMWRITE_WEBP_QUALITY,90]); print(out.shape)
