# her voice: every line several times, the one a machine understands best. her.py outdir sid
import json,sys,re,os,numpy as np,soundfile as sf; sys.path.insert(0,'/home/claude/tts/st')
from syn import load,say; from hear import hear
out,sid=sys.argv[1],int(sys.argv[2]); os.makedirs(out,exist_ok=True); L=json.load(open('her.json')); t=load(); pure=lambda s:re.sub('[^가-힣0-9]','',s)
def dist(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a):
        p=d[:]; d[0]=i+1
        for j,y in enumerate(b): d[j+1]=min(p[j+1]+1,d[j]+1,p[j]+(x!=y))
    return d[-1]
R={}
for k,s in enumerate(L):
    p=pure(s)
    if not p: continue
    txt=re.sub('^…+','',s).replace('…','… '); best=None
    for q in range(4):
        x,r=say(t,txt,sid,[.92,.9,.95,.88][q],14); e=dist(p,pure(hear(x,r))); 
        # quiet edges off
        a=np.abs(x)>.012; i0,i1=np.argmax(a),len(x)-np.argmax(a[::-1]); x=x[max(0,i0-int(.03*r)):min(len(x),i1+int(.12*r))]; d=len(x)/r; rate=len(p)/d; sc=e*3+abs(rate-5.2)*.5
        if best is None or sc<best[0]: best=(sc,e,x,r,d)
        if e==0 and q>=1: break
    sf.write(f'{out}/{k:02d}.wav',best[2],best[3]); R[k]=[s,best[1],round(best[4],2)]; print(k,s,'err',best[1],'%.2fs'%best[4],flush=True)
json.dump(R,open(out+'/list.json','w'),ensure_ascii=False)
