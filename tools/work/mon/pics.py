# the figures' picture sheets: phone format and ordinary copies
import sys,json,os,base64,cv2,numpy as np; sys.path.insert(0,'/home/claude/work/pk'); os.chdir('/home/claude/work/maze'); import importlib.util as iu
sp=iu.spec_from_file_location('pk','/home/claude/work/pk/packs.py'); pk=iu.module_from_spec(sp); sys.modules['pk']=pk; sp.loader.exec_module(pk); from concurrent.futures import ProcessPoolExecutor as PE
D='/home/claude/work/mon/'; W=['long','crawler','guard','woman']; F=[(f'mon/{2*i+p}',f'{D}bk/{m}_{p}_c.png') for i,m in enumerate(W) for p in(0,1)]+[(f'mon2/{2*i+p}',f'{D}bk/{m}_{p}_n.png') for i,m in enumerate(W) for p in(0,1)]
def web(f): i=cv2.imread(f,-1); return base64.b64encode(cv2.imencode('.webp',i,[cv2.IMWRITE_WEBP_QUALITY,90])[1].tobytes()).decode()
if __name__=='__main__':
    S='/home/claude/work/maze/site/'; full=len(sys.argv)>1
    with PE(2) as ex: E=list(ex.map(web,[f for _,f in F]))
    json.dump({k:e for (k,_),e in zip(F,E)},open(S+'x/tm.json','w'))
    if full:
        with PE(2) as ex: R=list(ex.map(pk.astc,[(f,6,1,30) for _,f in F]))
        json.dump({k:base64.b64encode(a+b).decode() for (k,_),(a,b) in zip(F,R)},open(S+'x/m1.json','w'))
    J=json.load(open(D+'mon.json')); J['tex']=dict(w=1024,h=1024,l=8,b=6,mip=1,an=4,arr=1,rep=0,a='x/m1.json',p='x/tm.json'); json.dump(J,open(S+'d/mon.json','w'),separators=(',',':')); print({f:round(os.path.getsize(S+f)/1e6,2) for f in('x/tm.json','d/mon.json','x/m1.json') if os.path.exists(S+f)})
