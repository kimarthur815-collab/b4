# pictures -> phone format (ASTC) and ordinary copies; writes the list and the models into scene.json
import sys,glob,os,json,base64
sys.path.insert(0,'/home/claude/work/pk'); import importlib.util as iu
sp=iu.spec_from_file_location('pk','/home/claude/work/pk/packs.py'); pk=iu.module_from_spec(sp); sys.modules['pk']=pk; sp.loader.exec_module(pk); from concurrent.futures import ProcessPoolExecutor as PE
tx,T=pk.tx,pk.T
def table():
    T.clear(); c=sorted(glob.glob('t/c[0-9].png')); n=sorted(glob.glob('t/n[0-9].png')); g=sorted(glob.glob('t/g[0-9][0-9].png')); tx('col','tCol',c,8,rep=1,an=8,arr=1); tx('nor','tNor',n,8,rep=1,an=4,arr=1); tx('gr','tGr',g,8,an=4,arr=1,two=0); tx('gc','tGc',['t/ceil2.png'],8,rep=1,an=2,two=0); tx('mask','tMask',['t/mask.png'],6,rep=1,an=8); tx('dirt','tDirt',['t/dirt.png'],8,rep=1,an=4); tx('ob','tOb',sorted(glob.glob('t/o[0-9].png')),6,rep=1,an=4,arr=1); tx('obn','tObN',sorted(glob.glob('t/om[0-9].png')),8,rep=1,an=2,arr=1)
def plain(f): import cv2,numpy as np; i=cv2.imread(f,cv2.IMREAD_UNCHANGED); i=i if i.ndim==3 else cv2.cvtColor(i,cv2.COLOR_GRAY2BGR); i=i if i.shape[2]==3 else np.dstack([i[...,:3],np.maximum(i[...,3],1)]); return base64.b64encode(cv2.imencode('.webp',i,[cv2.IMWRITE_WEBP_QUALITY,95 if 'mask' in f else 86])[1].tobytes()).decode()
if __name__=='__main__':
    O='site/x'; table(); J=dict(mo=json.load(open('models.json'))); J['tex']={k:{a:b for a,b in v.items() if a!='files'} for k,v in T.items()}; [os.remove(f) for f in glob.glob(O+'/*')]; P=[(k,l,f) for k,v in T.items() for l,f in enumerate(v['files'])]
    with PE(2) as ex: E=list(ex.map(plain,[p[2] for p in P]))
    packs=[{},{}]
    for (k,l,f),e in zip(P,E): packs[0 if k in('col','nor','gr') else 1][f'{k}/{l}']=e
    import cv2; g=cv2.resize(cv2.imread('t/ceil2.png')[...,1],(128,128),interpolation=cv2.INTER_AREA); J['low']=base64.b64encode(g.tobytes()).decode()
    J['plain']=[]
    for n,p in enumerate(packs): json.dump(p,open(f'{O}/t{n+1}.json','w')); J['plain'].append(f'x/t{n+1}.json')
    sz=lambda *a: sum(os.path.getsize('site/'+f) for f in a); base=sz('d/shapes.json'); J['total']=[0,base+sz(*J['plain'])]
    if len(sys.argv)>1:
        with PE(2) as ex: R=list(ex.map(pk.astc,[(f,T[k]['b'],T[k]['mip'],40 if k in('mask','ob') else 15) for k,l,f in P]))
        e=lambda b: base64.b64encode(b).decode(); one={};two={}
        for (k,l,f),(a,b) in zip(P,R):
            if T[k]['two']: one[f'{k}/{l}']=e(b); two[f'{k}/{l}']=e(a)
            else: one[f'{k}/{l}']=e(a+b)
        w=lambda n,d: json.dump(d,open(f'{O}/{n}.json','w'),separators=(',',':')); w('1',one); G=[['mask','dirt','nor'],['col'],['ob','obn']]; J['big']=[]
        for i,g in enumerate(G): w(f'2{i}',{n:v for n,v in two.items() if n.split('/')[0] in g}); J['big'].append(f'x/2{i}.json')
        J['total'][0]=base+sz('x/1.json')
    json.dump(J,open('site/d/scene.json','w'),separators=(',',':')); print({f:round(os.path.getsize(f)/1e6,1) for f in sorted(glob.glob(O+'/*'))},'total',[round(t/1e6,1) for t in J['total']])
