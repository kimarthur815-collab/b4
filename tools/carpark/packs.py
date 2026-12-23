# pictures -> phone format (ASTC) and ordinary copies for computers; writes the list into scene.json
import cv2,numpy as np,json,base64,os,sys,glob,hashlib
from concurrent.futures import ProcessPoolExecutor as PE
O='site/x'; os.makedirs(O,exist_ok=True); os.makedirs('ac',exist_ok=True)
S='concrete'; T={}
def tx(k,u,files,b,mip=1,rep=0,an=1,two=1,arr=0): i=cv2.imread(files[0],cv2.IMREAD_UNCHANGED); T[k]=dict(u=u,w=i.shape[1],h=i.shape[0],l=len(files),b=b,mip=mip,rep=rep,an=an,two=two,arr=arr,files=files)
def table():
    T.clear(); n=7; tx('col','tCol',[f't/c{i}.png' for i in range(n)],8,rep=1,an=8,arr=1); tx('nor','tNor',[f't/n{i}.png' for i in range(n)],8,rep=1,an=4,arr=1); tx('rm','tRm',['t/lmr.png'],6,an=4); tx('fl','tFl',['t/lmf.png'],6,an=4); tx('rc','tRc',['t/lcr.png'],6,mip=0,two=0); tx('fc','tFc',['t/lcf.png'],6,mip=0,two=0); tx('mask','tMask',['t/mask.png'],6,an=8); tx('dr','tDr',['t/dr.png'],8); tx('df','tDf',['t/df.png'],8,two=0,an=2); tx('ceil','tCeil',['t/ceil.png'],6); tx('probe','tProbe',['t/probe.png'],4,two=0)
    o=sorted(glob.glob('t/o[0-9].png')) or ['t/blank.png']; tx('ob','tOb',o,6,rep=1,an=4,arr=1); m=sorted(glob.glob('t/om[0-9].png')) or ['t/blankn.png']; tx('obn','tObN',m,8,rep=1,an=2,arr=1)
def rgba(i): 
    if i.ndim==2: i=cv2.cvtColor(i,cv2.COLOR_GRAY2BGR)
    return cv2.cvtColor(i,cv2.COLOR_BGR2RGBA if i.shape[2]==3 else cv2.COLOR_BGRA2RGBA)
def astc(a):
    f,b,mip,q=a; h=hashlib.md5(open(f,'rb').read()+f'{b}{mip}{q}'.encode()).hexdigest(); c=f'ac/{h}.npz'
    if os.path.exists(c): z=np.load(c); return z['a'].tobytes(),z['b'].tobytes()
    import astc_encoder as ae
    i=rgba(cv2.imread(f,cv2.IMREAD_UNCHANGED)); H,W=i.shape[:2]; cx=ae.ASTCContext(ae.ASTCConfig(ae.ASTCProfile.LDR,b,b,1,q)); sw=ae.ASTCSwizzle.from_str('RGBA'); m=i.astype('f4'); w,h_=W,H; L=[]
    while True:
        L.append(bytes(cx.compress(ae.ASTCImage(ae.ASTCType.U8,w,h_,data=m.round().clip(0,255).astype('u1').tobytes()),sw)))
        if not mip or (w==1 and h_==1): break
        w,h_=max(1,w//2),max(1,h_//2); m=cv2.resize(m,(w,h_),interpolation=cv2.INTER_AREA).reshape(h_,w,-1)
    a0,b0=np.frombuffer(L[0],'u1'),np.frombuffer(b''.join(L[1:]) or b'\0','u1'); np.savez(c,a=a0,b=b0); return a0.tobytes(),b0.tobytes()
def plain(f): i=cv2.imread(f,cv2.IMREAD_UNCHANGED); i=i if i.ndim==3 else cv2.cvtColor(i,cv2.COLOR_GRAY2BGR); i=i if i.shape[2]==3 else np.dstack([i[...,:3],np.maximum(i[...,3],1)]); hi=any(s in f for s in('lm','mask','ceil','probe','t/d')); lo='/lc' in f; return base64.b64encode(cv2.imencode('.webp',i,[cv2.IMWRITE_WEBP_QUALITY,101 if lo else 96 if hi else 86])[1].tobytes()).decode()
if __name__=='__main__':
    if not os.path.exists('t/blank.png'): cv2.imwrite('t/blank.png',np.full((4,4,3),180,'u1')); cv2.imwrite('t/blankn.png',np.dstack([np.full((4,4),255,'u1'),np.full((4,4),128,'u1'),np.full((4,4),128,'u1')]))
    table(); J=json.load(open('site/d/scene.json')); J['tex']={k:{a:b for a,b in v.items() if a!='files'} for k,v in T.items()}; [os.remove(f) for f in glob.glob(O+'/*')]
    P=[(k,l,f) for k,v in T.items() for l,f in enumerate(v['files'])]
    with PE(2) as ex: E=list(ex.map(plain,[p[2] for p in P])); 
    packs=[{},{}]
    for (k,l,f),e in zip(P,E): packs[0 if k in('col','nor') else 1][f'{k}/{l}']=e
    J['plain']=[]; 
    for n,p in enumerate(packs): json.dump(p,open(f'{O}/t{n+1}.json','w')); J['plain'].append(f'x/t{n+1}.json')
    sz=lambda *a: sum(os.path.getsize('site/'+f) for f in a); base=sz('d/shapes.json'); J['total']=[0,base+sz(*J['plain'])]
    if len(sys.argv)>1:
        with PE(2) as ex: R=list(ex.map(astc,[(f,T[k]['b'],T[k]['mip'],40 if k in('rm','fl','mask','ob') else 15) for k,l,f in P]))
        e=lambda b: base64.b64encode(b).decode(); one={};two={}
        for (k,l,f),(a,b) in zip(P,R):
            if T[k]['two']: one[f'{k}/{l}']=e(b); two[f'{k}/{l}']=e(a)
            else: one[f'{k}/{l}']=e(a+b)
        w=lambda n,d: json.dump(d,open(f'{O}/{n}.json','w'),separators=(',',':')); w('1',one); G=[['fl','rm','mask','dr','ceil'],['col'],['ob','obn','nor']]; J['big']=[]
        for i,g in enumerate(G): w(f'2{i}',{n:v for n,v in two.items() if n.split('/')[0] in g}); J['big'].append(f'x/2{i}.json')
        J['total'][0]=base+sz('x/1.json')
    json.dump(J,open('site/d/scene.json','w'),separators=(',',':')); print({f:round(os.path.getsize(f)/1e6,1) for f in sorted(glob.glob(O+'/*'))},'total',[round(t/1e6,1) for t in J['total']])
