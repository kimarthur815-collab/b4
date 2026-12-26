import cv2,sys,numpy as np
V=[]
for f in sys.argv[2:]:
    a=cv2.imread(f,cv2.IMREAD_UNCHANGED).astype(np.float32)/65535; al=a[...,3:4]; m=a[...,:3].mean(2,keepdims=True); s=np.percentile(m[al[...,0]>.8],98); x=(np.clip(m/s,0,1)**(1/2.2))*255; bg=np.zeros((*al.shape[:2],3)); bg[:]=(70,60,40); o=np.repeat(x,3,2)*al+bg*(1-al); print(f,a.shape,'98% at',round(float(s),3),'max',round(float(m.max()),3),'cover',round(float(al.mean()),3)); V.append(o.clip(0,255).astype(np.uint8))
W=max(v.shape[1] for v in V); cv2.imwrite(sys.argv[1],np.vstack([cv2.resize(v,(W,round(v.shape[0]*W/v.shape[1]))) for v in V]),[1,92])
