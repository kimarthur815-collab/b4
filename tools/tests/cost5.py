# time of one picture without and with each of the five close by
import asyncio,http.server,threading,functools,json
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/work/maze/site')); threading.Thread(target=srv.serve_forever,daemon=True).start()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']); c=await b.new_context(viewport={'width':860,'height':412},device_scale_factor=1.3); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:300])); await pg.add_init_script('window.__still=true;window.__seed=5;window.__lv=0;'); await pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); await pg.wait_for_function('window.__ready===true',timeout=280000)
        r=await pg.evaluate('''async()=>{ const g=window.__game,{HU,G,me,app}=g,gl=app.gl,px=new Uint8Array(4),O=[]; if(!g.BO.dressed) await app.beings(); G.stirAt=G.echoAt=G.manAt=1e9; HU.mode='off'; const go=(n)=>{ let best=1e9; for(let k=0;k<n;k++){ const t=performance.now(); g.draw(3+k*.03); gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px); best=Math.min(best,performance.now()-t); } return Math.round(best); };
          for(const to of [0,1]) for(const w of [null,'long','cover','crawler','guard','woman',null]){ HU.clear(); g.turnTorch(!!to); g.torch(to); g.set({x:1.2,z:3.35,yaw:1.6,ty:1.6,pitch:-.08,tp:-.08}); g.look(); G.step(.05); if(w){ const b=HU.born(w,4.2,3.3,-1.55); b.called=b.tame=true; for(let k=0;k<4;k++){ g.look(); G.step(.05); } } O.push([to?'torch':'plain',w||'nobody',go(5)]); await new Promise(r=>setTimeout(r,0)); }
          return O; }'''); [print(x) for x in r]; await b.close()
asyncio.run(main())
