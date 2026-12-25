# the pictures of her came on green. nothing of her is green, so how green a pixel is tells how much of it is background
import cv2,numpy as np,os
PICS=os.path.dirname(os.path.abspath(__file__))+'/pics/'; NAMES=('calm','shy','happy','odd','wide','hurt','shut')
# calm: upright. shy, happy (laughs), odd (black eyes, smiles), wide (frightened), hurt, shut (eyes closed): her head to one side
file=lambda n:PICS+n+('.png' if os.path.exists(PICS+n+'.png') else '.webp')
def key(n):
    """colours as they are without the green (0..1, rgb) and how much of her there is"""
    a=cv2.imread(file(n))[:,:,:3][:,:,::-1].astype(np.float32); H,W=a.shape[:2]
    c=np.concatenate([a[4:60,4:60].reshape(-1,3),a[4:60,-60:-4].reshape(-1,3)]); b=np.median(c,0); ex=lambda v:v[...,1]-np.maximum(v[...,0],v[...,2]); al=1-np.clip(ex(a)/ex(b),0,1); al=np.clip((al-.030)/.945,0,1)
    F=(a-(1-al[:,:,None])*b)/np.maximum(al[:,:,None],.06); F[:,:,1]=np.minimum(F[:,:,1],np.maximum(F[:,:,0],F[:,:,2])); F=np.clip(F,0,255)
    # where hardly anything is left the colour cannot be trusted: it is that of the hair next to it
    m=(al>.55).astype(np.float32); s=cv2.GaussianBlur(F*m[:,:,None],(0,0),4)/np.maximum(cv2.GaussianBlur(m,(0,0),4),1e-3)[:,:,None]; k=np.clip((al-.12)/.40,0,1)[:,:,None]; F=F*k+np.minimum(s,F.max(2,keepdims=True)*0+60)*(1-k); return F/255,al,b
if __name__=='__main__':
    V=[]
    for n in NAMES:
        F,al,b=key(n); print(n,F.shape,'green',b.round(),'solid',round(float((al>.99).mean()),3),'half',round(float(((al>.05)&(al<.95)).mean()),4)); g=np.clip(255*np.power(F*2.05,.82),0,255) if n!='calm' else np.clip(255*np.power(F*1.12,.95),0,255); B=np.full_like(g,0)+np.array([86,84,116],np.float32); v=g*al[:,:,None]+B*(1-al[:,:,None]); h=720; V.append(cv2.resize(v,(round(v.shape[1]*h/v.shape[0]),h),interpolation=cv2.INTER_AREA))
    cv2.imwrite('keyed.jpg',np.vstack([np.hstack(V[:4]),cv2.copyMakeBorder(np.hstack(V[4:]),0,0,0,sum(v.shape[1] for v in V[:4])-sum(v.shape[1] for v in V[4:]),cv2.BORDER_CONSTANT)])[:,:,::-1],[1,91])
