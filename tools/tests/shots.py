# close pictures of the five in viewing mode: shots.py out who:seconds[:closer] ...
import sys,asyncio,http.server,threading,functools,base64,os,cv2,json,numpy as np
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/work/maze/site')); threading.Thread(target=srv.serve_forever,daemon=True).start()
JS="""async(a)=>{ const {who,T,near,start,pitch}=a, g=window.__game,{M,me,G,HU,BO,app,HERE}=g,H=M.H; if(!BO.dressed) await app.beings(); HU.clear(); HU.mode='off'; g.fx({}); G.hold=false; g.turnTorch(false); document.getElementById('lamp').setAttribute('aria-pressed','false'); g.set({x:start[0],z:start[1],yaw:start[2],ty:start[2],pitch:-.03,tp:-.03,vx:0,vz:0}); app.around(Math.floor(me.x/H),Math.floor(me.z/H)); for(let b=-14;b<=14;b++) for(let q=-14;q<=14;q++) app.cellAt(HERE.i+q,HERE.j+b); await g.relight(); g.look(); G.stirAt=G.echoAt=G.manAt=1e9; Math.random=(s=>()=>{ s=(s*16807)%2147483647; return s/2147483647; })(a.seed||77); if(!HU.show(who)) return null; const b=HU.list[0]; let t=0; while(t<T){ t+=.05; g.clock(3+t); g.walk(.05); g.look(); G.step(.05); g.settle(.05); if(near&&t>T-1){ const d=Math.hypot(b.x-me.x,b.z-me.z),k=Math.min(1,.05/(1.001-(T-t))),w=d-near; if(w>0){ me.x+=(b.x-me.x)/d*w*k; me.z+=(b.z-me.z)/d*w*k; } } } if(pitch!==undefined&&pitch!==null){ me.pitch=me.tp=pitch; } me.yaw=me.ty=Math.atan2(b.x-me.x,-(b.z-me.z))+(a.off||0); g.look(); G.step(.001); if(g.bake.left()) await g.relight(); const r=g.draw(3+t); return [document.getElementById('view').toDataURL('image/jpeg',.94),r.err,b.mode,r.expo]; }"""
async def main():
    W,H=int(os.environ.get('VW',1200)),int(os.environ.get('VH',560)); st=json.loads(os.environ.get('START','[1.2,3.35,1.6]'))
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:500]))
        await pg.add_init_script('window.__still=true;window.__seed='+os.environ.get('SEED','5')+';window.__lv='+os.environ.get('LV','0')+';'); await pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); await pg.wait_for_function("window.__ready===true",timeout=280000)
        for q in sys.argv[2:]:
            w=q.split(':'); r=await pg.evaluate(JS,dict(who=w[0],T=float(w[1]),near=float(w[2]) if len(w)>2 and w[2] else 0,pitch=float(w[3]) if len(w)>3 and w[3] else None,start=st,off=float(w[4]) if len(w)>4 else 0)); 
            if not r: print(q,'no place'); continue
            print(q,r[1:],flush=True); open(f"{sys.argv[1]}_{w[0]}_{w[1]}.jpg",'wb').write(base64.b64decode(r[0].split(',')[1]))
        await b.close()
asyncio.run(main())
