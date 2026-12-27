# a layer of its own for what is painted for the cabin (and later for the insides of the cars): layer 5 of 'ob' and 'obn', for the telephone (ASTC) and for the computer (WebP)
import json,base64,io,sys,time,numpy as np,cv2,astc_encoder as ae; from PIL import Image
R='/home/claude/b4/m/'; O='/home/claude/work/things/out/'; b64=lambda b:base64.b64encode(b).decode()
RECT={'ceil':(2,2,1170,1099),'lid':(1178,2,548,518),'shaft':(1178,526,450,776),'glass':(2,1107,810,345)}
FLAT={'glass'}
A=np.zeros((2048,2048,4),np.uint8); A[...,3]=255; A[...,:3]=60; N=np.zeros((1024,1024,4),np.uint8); N[...]=(128,128,255,255)
src=json.load(open(O+'more5.json')) if len(sys.argv)>1 and sys.argv[1]=='more' else {}
for k,r in src.items(): RECT[k]=tuple(r)
for k,(x,y,w,h) in RECT.items():
    q=np.load(O+f'cab_{k}.npz'); c=q['c']; assert c.shape[:2]==(h,w),(k,c.shape); pad=2; A[y-pad:y+h+pad,x-pad:x+w+pad,:3]=cv2.copyMakeBorder(c,pad,pad,pad,pad,cv2.BORDER_REPLICATE)
    if 'a' in q.files: A[y-pad:y+h+pad,x-pad:x+w+pad,3]=cv2.copyMakeBorder(q['a'],pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=0)
    if k in FLAT: continue
    v=cv2.resize(q['n'].astype(np.float32),(w//2,h//2),interpolation=cv2.INTER_AREA); v/=np.linalg.norm(v,axis=2,keepdims=True); v=cv2.copyMakeBorder(((v*.5+.5)*255+.5).astype(np.uint8),1,1,1,1,cv2.BORDER_REPLICATE); N[y//2-1:y//2-1+v.shape[0],x//2-1:x//2-1+v.shape[1],:3]=v
cv2.imwrite('/tmp/ob5.png',cv2.cvtColor(A,cv2.COLOR_RGBA2BGRA)); cv2.imwrite('/tmp/obn5.png',cv2.cvtColor(N,cv2.COLOR_RGBA2BGRA))
def webp(a,q): f=io.BytesIO(); m=Image.fromarray(a); m=m if (a[...,3]<255).any() else m.convert('RGB'); m.save(f,'WEBP',quality=q,method=6,exact=True); return b64(f.getvalue())
def mips(a):
    L=[a]
    while max(L[-1].shape[:2])>1: x=L[-1]; L.append(cv2.resize(x,(max(1,x.shape[1]//2),max(1,x.shape[0]//2)),interpolation=cv2.INTER_AREA))
    return L
def astc(a,B,q):
    ctx=ae.ASTCContext(ae.ASTCConfig(ae.ASTCProfile.LDR,B,B,1,q)); sw=ae.ASTCSwizzle.from_str('RGBA'); big=b''; small=b''
    for l,m in enumerate(mips(a)):
        hh,ww=m.shape[:2]; d=ctx.compress(ae.ASTCImage(ae.ASTCType.U8,ww,hh,1,np.ascontiguousarray(m).tobytes()),sw); assert len(d)==-(-ww//B)*-(-hh//B)*16
        if l==0: big=d
        else: small+=d
    return big,small
size=lambda p:len(open(p,encoding='utf-8').read()); P=json.load(open(R+'x/t2.json')); J1=json.load(open(R+'x/1.json')); J2=json.load(open(R+'x/22.json')); w0,s0=size(R+'x/t2.json'),size(R+'x/1.json'); new='ob/5' not in P
P['ob/5']=webp(A,90); P['obn/5']=webp(N,92); print('webp',len(P['ob/5'])*3//4096,len(P['obn/5'])*3//4096,'KB'); t=time.time(); b,s=astc(A,6,60.); J2['ob/5'],J1['ob/5']=b64(b),b64(s); b,s=astc(N,8,60.); J2['obn/5'],J1['obn/5']=b64(b),b64(s); print('astc',round(time.time()-t),'s')
for f,j in (('x/t2.json',P),('x/1.json',J1),('x/22.json',J2)): json.dump(j,open(R+f,'w'),separators=(',',':'))
S=json.load(open(R+'d/scene.json')); S['tex']['ob']['l']=6; S['tex']['obn']['l']=6; S['total'][0]+=size(R+'x/1.json')-s0; S['total'][1]+=size(R+'x/t2.json')-w0; json.dump(S,open(R+'d/scene.json','w'),separators=(',',':'),ensure_ascii=False); print('total',S['total'],'check',len(json.loads(open(R+'d/scene.json').read())['mo']))
