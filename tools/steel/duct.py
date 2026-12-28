# the air duct once more, this time with zinc as it is: grains of a centimetre that hardly differ, instead of patches as large as a hand. draws it and puts it into its place on layer 3 of 'ob' and 'obn', for the telephone (only the blocks it covers) and for the computer
import sys,json,base64,io,numpy as np,cv2; sys.path.insert(0,'/home/claude/work/things'); from paint import *
R=sys.argv[1] if len(sys.argv)>1 else '/home/claude/b4/m/'; RECT=(1538,1816,506,150); b64=lambda b:base64.b64encode(b).decode()
def duct(k=1.5,w=1350,h=400):
    p=Panel(w,h,k,45); n=9000; P=np.column_stack([p.r.random(n)*w,p.r.random(n)*h]); G=p.r.random(n).astype(np.float32); best=np.full(p.X.shape,1e9,np.float32); fl=np.zeros((p.H,p.W),np.float32)
    for (x,y),g in zip(P,G):
        x0,x1,y0,y1=[int(max(0,v)) for v in ((x-32)*k,(x+32)*k,(y-32)*k,(y+32)*k)]; q=(p.X[y0:y1,x0:x1]-x)**2+(p.Y[y0:y1,x0:x1]-y)**2; b=best[y0:y1,x0:x1]; m=q<b; b[m]=q[m]; fl[y0:y1,x0:x1][m]=g
    fl=p.blur(fl,1.3); old=p.noise(420,4,.6)-.5; dull=p.noise(70,4,.6)-.5
    v=.200+.046*(fl-.5)+.050*old+.022*dull; p.c[:]=v[...,None]*(np.array([.975,1.0,1.018])+np.array([.05,.01,-.05])*np.clip(old,0,1)[...,None])
    a=p.X/w; b=p.Y/h; p.z+=(1-np.cos(2*np.pi*a))*(1-np.cos(2*np.pi*b))/4*5 # it bulges a little, and level at all its rims: every sheet stands beside its own mirror image, and there no fold may show
    for x in (0,w): p.up(np.abs(p.X-x)-26,9,2.5); p.cut(np.abs(p.X-x)-27,2,2,1)
    for x in (13,w-13):
        for y in range(28,h,86): p.dome(p.ci(x,y,7),4,7); p.fill(p.ci(x,y,7),(.16,.155,.15),.6)
    tape=p.rr(w*.62,h/2,74,h+20,0); p.up(tape,.8,1); p.fill(tape,(.245,.245,.240),0); p.z+=np.where(tape<0,(p.noise(14,2)-.5)*.35,0)
    s=p.age(wear=.30,rust=.95,dirt=.45,drip=[(20,0,60,260,.35),(w-20,0,60,220,.32),(w*.3,0,160,150,.16),(w*.62,0,90,200,.20)],scratch=26,steel=(.17,.165,.16)); s.c=s.c.astype(np.float32); s.c=cv2.GaussianBlur(s.c,(0,0),.7); return s
s=duct(); x,y,w,h=RECT; c,nn=s.out(w/1350,.7); c=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA); c=np.clip(c.astype(np.float32)*1.20,0,255).astype(np.uint8); cv2.imwrite('/tmp/lay/duct_new.png',cv2.resize(c[...,::-1],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)); print('mean',c.reshape(-1,3).mean(0).round(1),'std',c.std().round(1))
if 'draw' in sys.argv: sys.exit()
import astc_encoder as ae; from PIL import Image
P=json.load(open(R+'x/t2.json')); J1=json.load(open(R+'x/1.json')); J2=json.load(open(R+'x/22.json')); im=lambda k:np.array(Image.open(io.BytesIO(base64.b64decode(P[k]))).convert('RGBA'))
def webp(a,q): f=io.BytesIO(); m=Image.fromarray(a); m=m if (a[...,3]<255).any() else m.convert('RGB'); m.save(f,'WEBP',quality=q,method=6,exact=True); return b64(f.getvalue())
def mips(a):
    L=[a]
    while max(L[-1].shape[:2])>1: q=L[-1]; L.append(cv2.resize(q,(max(1,q.shape[1]//2),max(1,q.shape[0]//2)),interpolation=cv2.INTER_AREA))
    return L
def splice(key,a,B,rc,q):
    big=bytearray(base64.b64decode(J2[key])); small=bytearray(base64.b64decode(J1[key])); ctx=ae.ASTCContext(ae.ASTCConfig(ae.ASTCProfile.LDR,B,B,1,q)); sw=ae.ASTCSwizzle.from_str('RGBA'); off=0; n=0; x,y,w,hgt=rc
    for l,m in enumerate(mips(a)):
        hh,ww=m.shape[:2]; bw,bh=-(-ww//B),-(-hh//B); buf=big if l==0 else small; o0=0 if l==0 else off
        x0,x1,y0,y1=(x>>l)//B,min(bw-1,((x+w)>>l)//B),(y>>l)//B,min(bh-1,((y+hgt)>>l)//B); W,H=(x1-x0+1)*B,(y1-y0+1)*B; q_=m[y0*B:y0*B+H,x0*B:x0*B+W]; p=cv2.copyMakeBorder(q_,0,H-q_.shape[0],0,W-q_.shape[1],cv2.BORDER_REPLICATE)
        d=ctx.compress(ae.ASTCImage(ae.ASTCType.U8,W,H,1,np.ascontiguousarray(p).tobytes()),sw); nb=x1-x0+1
        for r in range(y1-y0+1): t=o0+((y0+r)*bw+x0)*16; buf[t:t+nb*16]=d[r*nb*16:(r+1)*nb*16]; n+=nb
        if l: off+=bw*bh*16
    assert off==len(small),(off,len(small)); J2[key]=b64(bytes(big)); J1[key]=b64(bytes(small)); print(key,'blocks',n)
a=im('ob/3'); n=im('obn/3'); pad=2; a[y-pad:y+h+pad,x-pad:x+w+pad,:3]=cv2.copyMakeBorder(c,pad,pad,pad,pad,cv2.BORDER_REPLICATE); a[y-pad:y+h+pad,x-pad:x+w+pad,3]=255
v=cv2.resize(nn.astype(np.float32),(w//2,h//2),interpolation=cv2.INTER_AREA); v/=np.linalg.norm(v,axis=2,keepdims=True); v=cv2.copyMakeBorder(((v*.5+.5)*255+.5).astype(np.uint8),1,1,1,1,cv2.BORDER_REPLICATE); n[y//2-1:y//2-1+v.shape[0],x//2-1:x//2-1+v.shape[1],:3]=v; print('normals',v.reshape(-1,3).std(0).round(2))
P['ob/3']=webp(a,94); P['obn/3']=webp(n,95); splice('ob/3',a,6,(x-pad,y-pad,w+2*pad,h+2*pad),80.); splice('obn/3',n,8,((x-pad)//2,(y-pad)//2,w//2+2*pad,h//2+2*pad),80.)
for f,j in (('x/t2.json',P),('x/1.json',J1),('x/22.json',J2)): json.dump(j,open(R+f,'w'),separators=(',',':'))
size=lambda p:len(open(p,encoding='utf-8').read()); print('bytes',size(R+'x/t2.json'),size(R+'x/1.json'))
