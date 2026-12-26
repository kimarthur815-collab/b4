# pack.py prefix out.webp [width] [quality] : the three lights as red, green, blue (square roots, multiplied by how dense it is), and how dense it is
import cv2,sys,numpy as np
from PIL import Image
pre,out=sys.argv[1],sys.argv[2]; W=int(sys.argv[3]) if len(sys.argv)>3 else 0; Q=int(sys.argv[4]) if len(sys.argv)>4 else 80; L=[]
for k in 'abc':
    a=cv2.imread(f'{pre}_{k}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/65535; al=a[...,3]; m=a[...,:3].mean(2); s=np.percentile(m[al>.8],99.3); print(k,'one is',round(float(s),4),'middle',round(float(np.median(m[al>.8])/s),3)); L.append(np.sqrt(np.clip(m/s,0,1.0)*al))
x=np.dstack(L+[al])
if W: x=cv2.resize(x,(W,round(W*x.shape[0]/x.shape[1])),interpolation=cv2.INTER_AREA)
Image.fromarray((x*255+.5).clip(0,255).astype(np.uint8),'RGBA').save(out,quality=Q,method=6,alpha_quality=80,exact=True); import os; print(x.shape,os.path.getsize(out),'bytes')
