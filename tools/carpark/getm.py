import json,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor as P
res=sys.argv[1]; J=[]
for n in sys.argv[2:]:
    d=json.loads(subprocess.run(['curl','-sS',f'https://api.polyhaven.com/files/{n}'],capture_output=True,text=True).stdout); g=d['gltf'][res]['gltf']; os.makedirs(f'pm/{n}/textures',exist_ok=True); J.append((g['url'],f'pm/{n}/{n}.gltf',g['size']))
    for k,v in g['include'].items(): J.append((v['url'],f'pm/{n}/{k}',v['size']))
def dl(j):
    if not(os.path.exists(j[1]) and os.path.getsize(j[1])==j[2]): os.makedirs(os.path.dirname(j[1]),exist_ok=True); subprocess.run(['curl','-sS','-o',j[1],j[0]])
with P(10) as ex: list(ex.map(dl,J))
print(len(J),round(sum(j[2] for j in J)/1e6,1),'MB')
