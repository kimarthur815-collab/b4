# same packs as the phone gets, but in a format this computer's browser can read: tests the phone code path
import etcpak,cv2,numpy as np,json,base64,shutil,os,packs,time
D='/tmp/bsite3'; shutil.rmtree(D,ignore_errors=True); shutil.copytree('site',D,ignore=shutil.ignore_patterns('x')); os.makedirs(D+'/x'); t=time.time(); packs.table(); T=packs.T; pk=packs.pk
def bc7(i):
    h,w=i.shape[:2]; H,W=(h+3)//4*4,(w+3)//4*4; q=np.zeros((H,W,4),'u1'); q[:h,:w]=i; q[h:]=q[h-1:h]; q[:,w:]=q[:,w-1:w]; return etcpak.compress_bc7(np.ascontiguousarray(q).tobytes(),W,H,None)
one={};two={}; e=lambda b: base64.b64encode(b).decode()
for k,v in T.items():
    for l,f in enumerate(v['files']):
        i=pk.rgba(cv2.imread(f,cv2.IMREAD_UNCHANGED)); h,w=i.shape[:2]; L=[]; m=i
        while True:
            L.append(bc7(m))
            if not v['mip'] or (w==1 and h==1): break
            w,h=max(1,w//2),max(1,h//2); m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).reshape(h,w,4)
        if v['two']: one[f'{k}/{l}']=e(b''.join(L[1:])); two[f'{k}/{l}']=e(L[0])
        else: one[f'{k}/{l}']=e(b''.join(L))
w=lambda n,d: json.dump(d,open(f'{D}/x/{n}.json','w')); w('1',one); G=[['mask','dirt','nor'],['col'],['ob','obn']]
for i,g in enumerate(G): w(f'2{i}',{n:v for n,v in two.items() if n.split('/')[0] in g})
J=json.load(open(D+'/d/scene.json')); [v.update(b=4) for v in J['tex'].values()]; json.dump(J,open(D+'/d/scene.json','w')); print(round(time.time()-t),'s',{f:round(os.path.getsize(D+'/x/'+f)/1e6,1) for f in os.listdir(D+'/x')})
