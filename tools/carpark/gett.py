import json,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor as P
res=sys.argv[1]; maps=sys.argv[2].split(','); J=[]
for n in sys.argv[3:]:
    f=f'tx/{n}.json'
    if not os.path.exists(f): open(f,'w').write(subprocess.run(['curl','-sS',f'https://api.polyhaven.com/files/{n}'],capture_output=True,text=True).stdout)
    d=json.load(open(f))
    for k in maps:
        if k in d and res in d[k]: v=d[k][res]['jpg']; o=f'tx/{n}_{k}_{res}.jpg'; J.append((v['url'],o,v['size']))
        else: print('no',n,k,list(d)[:12])
def g(j):
    if not(os.path.exists(j[1]) and os.path.getsize(j[1])==j[2]): subprocess.run(['curl','-sS','-o',j[1],j[0]])
with P(8) as ex: list(ex.map(g,J))
