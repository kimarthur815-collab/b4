# the drawn sheets go into the free corners of the picture stacks: layers 3 and 4 of 'ob' and 'obn', for the telephone (ASTC) and for the computer (WebP). every other block stays as it is
import json,base64,io,sys,numpy as np,cv2,astc_encoder as ae; from PIL import Image
R=sys.argv[1] if len(sys.argv)>1 else '/home/claude/b4/m/'; O='/home/claude/work/things/out/'; h=np.load(O+'hyd.npz'); s=np.load(O+'small.npz'); b64=lambda b:base64.b64encode(b).decode()
RECT={'hyd':(4,1026,1538,1000,394),'hys':(4,1026,1936,1000,99),'bell':(3,1538,1538,160,272),'gear':(3,1702,1538,195,270),'duct':(3,1538,1816,506,150),'chips':(3,1538,1974,504,54)}
rot=lambda a:np.rot90(a,1).copy()
def rotn(n): n=rot(n); return np.dstack([-n[...,1],n[...,0],n[...,2]])
fit=lambda a,k:cv2.resize(a,RECT[k][3:],interpolation=cv2.INTER_AREA)
C={'hyd':rot(h['c']),'hys':rot(h['cs']),'bell':s['bell_c'],'gear':s['gear_c'],'duct':np.clip(s['duct_c'].astype(np.float32)*1.22,0,255).astype(np.uint8),'chips':rot(s['chips_c'])}; N={'hyd':rotn(h['n'].astype(np.float32)),'hys':rotn(h['ns'].astype(np.float32)),'bell':s['bell_n'].astype(np.float32),'gear':s['gear_n'].astype(np.float32),'duct':s['duct_n'].astype(np.float32)}
AL={'chips':rot(s['chips_a'])}
P=json.load(open(R+'x/t2.json')); J1=json.load(open(R+'x/1.json')); J2=json.load(open(R+'x/22.json')); im=lambda k:np.array(Image.open(io.BytesIO(base64.b64decode(P[k]))).convert('RGBA'))
def webp(a,q): f=io.BytesIO(); m=Image.fromarray(a); m=m if (a[...,3]<255).any() else m.convert('RGB'); m.save(f,'WEBP',quality=q,method=6,exact=True); return b64(f.getvalue())
def mips(a):
    L=[a]
    while max(L[-1].shape[:2])>1: x=L[-1]; L.append(cv2.resize(x,(max(1,x.shape[1]//2),max(1,x.shape[0]//2)),interpolation=cv2.INTER_AREA))
    return L
def splice(key,a,B,rects,q):
    big=bytearray(base64.b64decode(J2[key])); small=bytearray(base64.b64decode(J1[key])); ctx=ae.ASTCContext(ae.ASTCConfig(ae.ASTCProfile.LDR,B,B,1,q)); sw=ae.ASTCSwizzle.from_str('RGBA'); off=0; n=0
    for l,m in enumerate(mips(a)):
        hh,ww=m.shape[:2]; bw,bh=-(-ww//B),-(-hh//B); buf=big if l==0 else small; o0=0 if l==0 else off; done=set()
        for (x,y,w,hgt) in rects:
            x0,x1,y0,y1=(x>>l)//B,min(bw-1,((x+w)>>l)//B),(y>>l)//B,min(bh-1,((y+hgt)>>l)//B); W,H=(x1-x0+1)*B,(y1-y0+1)*B; p=np.zeros((H,W,4),np.uint8); q_=m[y0*B:y0*B+H,x0*B:x0*B+W]; p[:q_.shape[0],:q_.shape[1]]=q_
            if q_.shape[0]<H: p[q_.shape[0]:]=p[q_.shape[0]-1:q_.shape[0]]
            if q_.shape[1]<W: p[:,q_.shape[1]:]=p[:,q_.shape[1]-1:q_.shape[1]]
            d=ctx.compress(ae.ASTCImage(ae.ASTCType.U8,W,H,1,np.ascontiguousarray(p).tobytes()),sw); nb=x1-x0+1
            for r in range(y1-y0+1): t=o0+((y0+r)*bw+x0)*16; buf[t:t+nb*16]=d[r*nb*16:(r+1)*nb*16]; n+=nb
        if l: off+=bw*bh*16
    assert off==len(small),(off,len(small)); J2[key]=b64(bytes(big)); J1[key]=b64(bytes(small)); print(key,'blocks',n)
for L in (3,4):
    a=im(f'ob/{L}'); n=im(f'obn/{L}'); a[...,3]=255; rc=[]
    if L==3: a[1536:,1536:]=(0,0,0,255); n[768:,768:]=(128,128,255,255)
    else: a[1536:,1024:]=(0,0,0,255); n[768:,512:]=(128,128,255,255)
    for k,(l,x,y,w,hg) in RECT.items():
        if l!=L: continue
        c=fit(C[k],k); pad=2; big=cv2.copyMakeBorder(c,pad,pad,pad,pad,cv2.BORDER_REPLICATE); a[y-pad:y+hg+pad,x-pad:x+w+pad,:3]=big; rc.append((x-pad,y-pad,w+2*pad,hg+2*pad))
        if k in AL: a[y-pad:y+hg+pad,x-pad:x+w+pad,3]=cv2.copyMakeBorder(cv2.resize(AL[k],(w,hg),interpolation=cv2.INTER_AREA),pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=0)
        if k in N: v=cv2.resize(N[k],(w//2,hg//2),interpolation=cv2.INTER_AREA); v/=np.linalg.norm(v,axis=2,keepdims=True); v=cv2.copyMakeBorder(((v*.5+.5)*255+.5).astype(np.uint8),1,1,1,1,cv2.BORDER_REPLICATE); n[y//2-1:y//2-1+v.shape[0],x//2-1:x//2-1+v.shape[1],:3]=v
    cv2.imwrite(f'/tmp/lay/ob{L}.png',cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA)[1500:,1000:]); w0,w1=len(P[f'ob/{L}']),len(P[f'obn/{L}']); P[f'ob/{L}']=webp(a,90); P[f'obn/{L}']=webp(n,92); print('webp',L,w0*3//4096,'->',len(P[f'ob/{L}'])*3//4096,'KB |',w1*3//4096,'->',len(P[f'obn/{L}'])*3//4096)
    area=[(1536,1536,511,511)] if L==3 else [(1024,1536,1023,511)]; splice(f'ob/{L}',a,6,area,60.); splice(f'obn/{L}',n,8,[tuple(v//2 for v in area[0])],60.)
for f,j in (('x/t2.json',P),('x/1.json',J1),('x/22.json',J2)): json.dump(j,open(R+f,'w'),separators=(',',':'))
S=json.load(open(R+'d/scene.json')); print(S['total'])
