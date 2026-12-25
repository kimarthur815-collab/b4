# every part of her on a sheet of its own, all in the light of the same evening
import json,os,sys
from woman import *
W,H,K=1400,1720,1.0
def sheet(f):
    p=Pen(W,H,K); f(p); return p.array().astype(np.float32)  # skia gives the colours as they are, not yet multiplied by how much of them there is
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
yy,xx=np.mgrid[0:int(H*K),0:int(W*K)].astype(np.float32)/K
def light(whole):
    A=whole[:,:,3]/255; h,w=A.shape
    sh=lambda dx,dy:cv2.warpAffine(A,np.float32([[1,0,-dx*K],[0,1,dy*K]]),(w,h))
    n=cv2.resize(np.random.default_rng(4).random((h//24+2,w//40+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    E=cv2.GaussianBlur(np.clip(A-sh(7,5),0,1),(0,0),1.1*K)*A*(.62+.55*n); G=np.clip(A-cv2.GaussianBlur(sh(26,16),(0,0),10*K),0,1)*.34*A
    C=cv2.GaussianBlur(np.clip(A-sh(-5,3),0,1),(0,0),1.0*K)*A*.45      # and the grey sky on the other side
    return np.clip(E+G,0,1),C
def grade(a,E,C):
    c=a[:,:,:3]/255; d=1-.34*ss(980,1680,yy); side=.86+.14*ss(330,820,xx); face=np.exp(-(((xx-690)/330)**2+((yy-520)/330)**2)); m=(d*side)[:,:,None]*(np.array([.880,.905,1.0],np.float32)+face[:,:,None]*np.array([.085,.055,.01],np.float32)); c=c*m
    Y=c.mean(2,keepdims=True); c=Y+(c-Y)*1.05; w=(ss(760,1180,xx)*.075)[:,:,None]*np.array([1,.70,.42],np.float32); c=1-(1-c)*(1-w); c=1-(1-c)*(1-E[:,:,None]*np.array([1.0,.77,.53],np.float32)*.95); c=1-(1-c)*(1-C[:,:,None]*np.array([.52,.66,.92],np.float32)); o=a.copy(); o[:,:,:3]=np.clip(c,0,1)*255; return o
def paste(b,a): al=a[:,:,3:4]/255; r=b.copy(); r[:,:,:3]=a[:,:,:3]*al+b[:,:,:3]*(1-al); r[:,:,3:4]=np.maximum(b[:,:,3:4],a[:,:,3:4]+b[:,:,3:4]*(1-al)); return r
if __name__=='__main__':
    from hair import STYLE,face_; from wrong import pall,eyes_,lips_,wet_; from PIL import Image
    out=sys.argv[1] if len(sys.argv)>1 else 'out/layers'; os.makedirs(out,exist_ok=True); [os.remove(f'{out}/{f}') for f in os.listdir(out)]; J={'w':W,'h':H,'p':{}}; S={}
    def save(name,f,E,C,q=94):
        a=grade(sheet(f),E,C); al=a[:,:,3]; ys,xs=np.where(al>2); x0,x1,y0,y1=(max(0,xs.min()-3),min(al.shape[1],xs.max()+4),max(0,ys.min()-3),min(al.shape[0],ys.max()+4)); Image.fromarray(np.clip(a[y0:y1,x0:x1],0,255).astype(np.uint8),'RGBA').save(f'{out}/{name}.webp',quality=q,alpha_quality=96,method=6,exact=False); J['p'][name]=[round(float(v)/K,1) for v in(x0,y0,x1-x0,y1-y0)]; S[name]=a
    for n,st in(('s','a'),('w','b')):   # straight, waves
        bk,fr,fl,sh=STYLE[st]; und=lambda p:(head(p,lambda:bk(p)),torso(p,lambda:body(p)),head(p,lambda:face_(p,st))); ov=lambda p:head(p,lambda:(fr(p),fl(p))); E,C=light(paste(sheet(und),sheet(ov))); save('under_'+n,und,E,C,90); save('over_'+n,ov,E,C,90); [save(f'wet{k}_{n}',lambda p:wet_(p,k,st),E,C,90) for k in(2,3)]
        if n=='s': common=(E,C)
    for k in EYES: save('e_'+k,lambda p:eyes(p,k),*common)
    for k in BROWS: save('b_'+k,lambda p:brows(p,k),*common)
    for k in MOUTHS: save('m_'+k,lambda p:lips(p,k),*common)
    save('blush',blush,*common)
    for k in(1,2,3): save(f'pall{k}',lambda p:pall(p,k),*common,86); save(f'e_x{k}',lambda p:eyes_(p,k),*common,90); save(f'm_x{k}',lambda p:lips_(p,k),*common,90)
    json.dump(J,open(f'{out}/her.json','w')); print({f:os.path.getsize(f'{out}/{f}')//1024 for f in sorted(os.listdir(out))},sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out))//1024,'KB')
