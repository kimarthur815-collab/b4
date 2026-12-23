# plain pictures of places, nobody in them: scenes.py out name:x,z,yaw,pitch[,torch[,level]] ...
import sys,asyncio,http.server,threading,functools,base64,os
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/work/maze/site')); threading.Thread(target=srv.serve_forever,daemon=True).start()
JS="""async(a)=>{ const g=window.__game,{M,me,G,HU,app,HERE}=g,H=M.H; HU.clear(); HU.mode='off'; g.fx({}); g.turnTorch(!!a.t); g.torch(a.t?1:0); g.set({x:a.x,z:a.z,yaw:a.y,ty:a.y,pitch:a.p,tp:a.p,vx:0,vz:0}); app.around(Math.floor(me.x/H),Math.floor(me.z/H)); for(let b=-14;b<=14;b++) for(let q=-14;q<=14;q++) app.cellAt(HERE.i+q,HERE.j+b); await g.relight(); g.look(); for(let k=0;k<8;k++) g.draw(3); const r=g.draw(3); return [document.getElementById('view').toDataURL('image/jpeg',.94),r.err,M.zone(Math.floor(me.x/H),Math.floor(me.z/H)),r.expo]; }"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']); W,H=int(os.environ.get('VW',1200)),int(os.environ.get('VH',560)); last=None
        for q in sys.argv[2:]:
            n,v=q.split(':'); v=[float(x) for x in v.split(',')]; lv=int(v[5]) if len(v)>5 else 0
            if lv!=last: c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:400])); await pg.add_init_script(f'window.__still=true;window.__seed=5;window.__lv={lv};'); await pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); await pg.wait_for_function("window.__ready===true",timeout=280000); last=lv
            r=await pg.evaluate(JS,dict(x=v[0],z=v[1],y=v[2],p=v[3],t=len(v)>4 and v[4]>0)); print(n,r[1:],flush=True); open(f'{sys.argv[1]}_{n}.jpg','wb').write(base64.b64decode(r[0].split(',')[1]))
        await b.close()
asyncio.run(main())
