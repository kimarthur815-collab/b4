# puts together what the ring needs: the light on every point of it, on everybody who watches, and the pictures -> m/d/ring.json
import numpy as np,cv2,json,base64,sys
from PIL import Image
import io
b64=lambda b:base64.b64encode(b).decode()
E=np.load('E.npy'); K=np.load('key.npy'); W=np.load('W.npy')
TOP=1.6; e=np.clip(E/TOP,0,1)**(1/3); lum=E@[.3,.6,.1]; share=np.clip((K@[.3,.6,.1])/np.maximum(lum,1e-5),0,1)
L=np.concatenate([np.round(e*255),np.round(share*255)[:,None]],1).astype(np.uint8)
w=np.round(np.clip(W/.16,0,1)**(1/3)*255).astype(np.uint8)
def webp(a,q,aq=None,mode='RGB'):
    f=io.BytesIO(); kw=dict(quality=q,method=6); 
    if aq is not None: kw['alpha_quality']=aq
    Image.fromarray(a,mode).save(f,'WEBP',**kw); return f.getvalue()
t0=np.load('t0.npy')[...,:3]; t1=np.load('t1.npy')[...,:3]; t0=webp(np.round(np.clip(t0,0,1)*255).astype(np.uint8),84); t1=webp(np.round(np.clip(t1,0,1)*255).astype(np.uint8),80)
a=cv2.imread('watch.png',-1); rgb=a[...,2::-1].astype(np.float32); al=a[...,3].astype(np.float32)/255
# the colour goes on a little beyond the edge, so that no dark line shows around anybody
c=rgb*al[...,None]; m=al.copy(); out=rgb.copy(); 
for r in (3,7,15,31):
    cb=cv2.blur(c,(r,r)); mb=cv2.blur(m,(r,r)); f=(al<.5)&(mb>1e-3); f2=f&(np.abs(out).sum(2)<1e-6) if r>3 else f; out[f2]=(cb/np.maximum(mb,1e-4)[...,None])[f2]
o=np.dstack([np.clip(np.round(out),0,255).astype(np.uint8),a[...,3]]); t2=webp(o,82,70,'RGBA')
print('canvas',len(t0)//1024,'cloth',len(t1)//1024,'crowd',len(t2)//1024,'light',L.nbytes//1024,'watchers',w.nbytes)
json.dump({'n':len(L),'top':TOP,'light':b64(L.tobytes()),'who':b64(w.tobytes()),'canvas':b64(t0),'cloth':b64(t1),'crowd':b64(t2)},open(sys.argv[1],'w'))
