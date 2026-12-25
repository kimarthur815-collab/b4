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
    out=sys.argv[1] if len(sys.argv)>1 else 'out/layers'; os.makedirs(out,exist_ok=True); U=sheet(under); O=sheet(over); w=paste(U,O); E,C=light(w); J={'w':W,'h':H,'p':{}}
    def save(name,a,crop=True):
        a=grade(a,E,C); al=a[:,:,3]; ys,xs=np.where(al>2); x0,x1,y0,y1=(max(0,xs.min()-3),min(al.shape[1],xs.max()+4),max(0,ys.min()-3),min(al.shape[0],ys.max()+4)); b=a[y0:y1,x0:x1]; from PIL import Image; Image.fromarray(np.clip(b,0,255).astype(np.uint8),'RGBA').save(f'{out}/{name}.webp',quality=92 if name in('under','over') else 94,alpha_quality=96,method=6,exact=False); J['p'][name]=[round(float(v)/K,1) for v in(x0,y0,x1-x0,y1-y0)]; return a
    S={'under':save('under',U),'over':save('over',O)}
    for k in EYES: S['e_'+k]=save('e_'+k,sheet(lambda p:eyes(p,k)))
    for k in BROWS: S['b_'+k]=save('b_'+k,sheet(lambda p:brows(p,k)))
    for k in MOUTHS: S['m_'+k]=save('m_'+k,sheet(lambda p:lips(p,k)))
    S['blush']=save('blush',sheet(blush)); json.dump(J,open(f'{out}/her.json','w')); print({f:os.path.getsize(f'{out}/{f}')//1024 for f in sorted(os.listdir(out))})
    def pose(e,b,m,bl=0):
        r=S['under']
        if bl: r=paste(r,S['blush'])
        for k in('b_'+b,'e_'+e,'m_'+m,'over'): r=paste(r,S[k])
        return r
    B=np.zeros((int(H*K),int(W*K),3),np.float32)+np.array([46,52,74],np.float32); V=[]
    for q in(('open','calm','shut'),('wide','up','o'),('soft','calm','smile',1),('away','sad','sad'),('happy','up','smile',1),('half','calm','a')):
        r=pose(*q); al=r[:,:,3:4]/255; V.append((r[:,:,:3]*al+B*(1-al))[:,:,::-1])
    cv2.imwrite('out/w3.jpg',np.clip(V[0],0,255).astype(np.uint8),[1,93]); F=[np.clip(v[130:800,360:1040],0,255).astype(np.uint8) for v in V]; cv2.imwrite('out/w3f.jpg',np.vstack([np.hstack(F[:3]),np.hstack(F[3:])]),[1,92])
