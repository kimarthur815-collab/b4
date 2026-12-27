# layer 6 of 'ob' and 'obn': the walls of the elevator, and what else is made of sheet steel. its fourth channel says where the steel is bare: only there it shines. two small pictures go to layer 5
import json,base64,io,sys,time,numpy as np,cv2; sys.argv=[sys.argv[0]]+sys.argv[1:]
import astc_encoder as ae; from PIL import Image
R='/home/claude/b4/m/'; O='/home/claude/work/things/out/'; b64=lambda b:base64.b64encode(b).decode()
P6={'L':(2,2,806,1191),'R':(812,2,806,1191),'keys':(1622,2,394,1181),'K':(2,1197,780,445),'sl':(2,1801,1191,181),'proof':(1200,1801,163,231),'skirt':(2,1650,780,65),'door':(786,1197,1224,600),'shut':(1370,1801,360,108)}
P5={'rule':(1644,1130,400,280),'tile':(818,1107,340,340)}
LIE={'sl','door'} # these lie on their side
def bare(c):
    a=(c.astype(np.float32)/255)**2; l=a@np.array((.3,.6,.1),np.float32)/.537; mx=a.max(2); sat=(mx-a.min(2))/np.maximum(mx,1e-4); s=lambda x,p,q: (lambda t:t*t*(3-2*t))(np.clip((x-p)/(q-p),0,1)); m=s(l,.40,.78)*(1-s(l,1.16,1.34))*(1-s(sat,.20,.38)); return (m*255+.5).astype(np.uint8)
def lay(A,N,k,r,metal):
    try: q=np.load(O+f'cab_{k}.npz')
    except FileNotFoundError: return print('no',k)
    x,y,w,h=r; c=q['c']; n=q['n'].astype(np.float32); m=q['m'] if 'm' in q.files else bare(c) if metal and k not in('proof','door','shut') else np.zeros(c.shape[:2],np.uint8)
    if k in LIE: c=c.transpose(1,0,2); n=n.transpose(1,0,2); n=np.dstack([-n[...,1],-n[...,0],n[...,2]]); m=m.T
    assert c.shape[:2]==(h,w),(k,c.shape,(h,w)); p=2; B=lambda a: cv2.copyMakeBorder(np.ascontiguousarray(a),p,p,p,p,cv2.BORDER_REPLICATE if k!='tile' else cv2.BORDER_WRAP); A[y-p:y+h+p,x-p:x+w+p,:3]=B(c)
    if metal: A[y-p:y+h+p,x-p:x+w+p,3]=B(m)
    b=cv2.copyMakeBorder(np.ascontiguousarray(n),2,2,2,2,cv2.BORDER_REPLICATE if k!='tile' else cv2.BORDER_WRAP); x0,y0=(x-2)&~1,(y-2)&~1; F=np.zeros((((y+h+2)-y0+1)//2*2,((x+w+2)-x0+1)//2*2,3),np.float32); F[...,2]=1; F[y-2-y0:y-2-y0+b.shape[0],x-2-x0:x-2-x0+b.shape[1]]=b; v=cv2.resize(F,(F.shape[1]//2,F.shape[0]//2),interpolation=cv2.INTER_AREA); v/=np.linalg.norm(v,axis=2,keepdims=True); N[y0//2:y0//2+v.shape[0],x0//2:x0//2+v.shape[1],:3]=((v*.5+.5)*255+.5).astype(np.uint8)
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
size=lambda p:len(open(p,encoding='utf-8').read()); P=json.load(open(R+'x/t2.json')); J1=json.load(open(R+'x/1.json')); J2=json.load(open(R+'x/22.json')); w0,s0,g0=size(R+'x/t2.json'),size(R+'x/1.json'),size(R+'x/22.json')
Q=float(sys.argv[1]) if len(sys.argv)>1 else 60.
def store(l,A,N,q=90):
    P[f'ob/{l}']=webp(A,q); P[f'obn/{l}']=webp(N,92); t=time.time(); b,s=astc(A,6,Q); J2[f'ob/{l}'],J1[f'ob/{l}']=b64(b),b64(s); b,s=astc(N,8,Q); J2[f'obn/{l}'],J1[f'obn/{l}']=b64(b),b64(s); print('layer',l,'webp',len(P[f'ob/{l}'])*3//4096,len(P[f'obn/{l}'])*3//4096,'KB, astc in',round(time.time()-t,1),'s')
A=np.zeros((2048,2048,4),np.uint8); A[...,:3]=150; A[...,3]=255; N=np.zeros((1024,1024,4),np.uint8); N[...]=(128,128,255,255)
for k,r in P6.items(): lay(A,N,k,r,True)
cv2.imwrite('/tmp/ob6.png',cv2.cvtColor(A,cv2.COLOR_RGBA2BGRA)); cv2.imwrite('/tmp/obn6.png',cv2.cvtColor(N,cv2.COLOR_RGBA2BGRA)); store(6,A,N)
if 'five' not in sys.argv: pass
A5=cv2.cvtColor(cv2.imread('/tmp/ob5.png',cv2.IMREAD_UNCHANGED),cv2.COLOR_BGRA2RGBA); N5=cv2.cvtColor(cv2.imread('/tmp/obn5.png',cv2.IMREAD_UNCHANGED),cv2.COLOR_BGRA2RGBA)
for k,r in P5.items(): lay(A5,N5,k,r,False)
cv2.imwrite('/tmp/ob5b.png',cv2.cvtColor(A5,cv2.COLOR_RGBA2BGRA)); store(5,A5,N5)
for f,j in (('x/t2.json',P),('x/1.json',J1),('x/22.json',J2)): json.dump(j,open(R+f,'w'),separators=(',',':'))
S=json.load(open(R+'d/scene.json')); S['tex']['ob']['l']=7; S['tex']['obn']['l']=7; S['total'][0]+=size(R+'x/1.json')-s0; S['total'][1]+=size(R+'x/t2.json')-w0; json.dump(S,open(R+'d/scene.json','w'),separators=(',',':')); print('total',S['total'],'22:',size(R+'x/22.json')-g0)
