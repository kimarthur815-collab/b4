# fetch every movement that has been laid onto a figure
import json,glob,subprocess,os
N={'01a2a0ca-2ff5':'guard_patrol1','01a2a0f1-0a51':'guard_walk2','01a2a0f1-0f6f':'guard_run1','01a2a0f1-1157':'guard_grab1','01a2a0f1-3331':'guard_cover1','01a2a0ca-3218':'crawler_crawl1','01a2a0f1-17cd':'crawler_gallop1','01a2a0f1-1375':'long_stalk1','01a2a0f1-1593':'long_bend1','01a2a0f1-19c4':'woman_raise1','01a2a0f1-1bb5':'woman_walk1','01a2a0f1-1dd5':'woman_grab1'}
try: N.update(json.load(open('/home/claude/work/mon/clip/names.json')))
except Exception: pass
for f in sorted(glob.glob('/tmp/claude-tool-results/*/*.txt'),key=os.path.getmtime):
    t=open(f).read()
    if '"animations"' not in t[:40]: continue
    for a in json.loads(t)['animations']:
        n=N.get(a['task_id'][:13]); p=f'/home/claude/work/mon/clip/{n}.glb'
        if n and not os.path.exists(p): print(n,subprocess.run(['curl','-s','-m','60','-o',p,'-w','%{http_code} %{size_download}',a['download_url']],capture_output=True,text=True).stdout)
        elif not n: print('unknown',a['task_id'])
