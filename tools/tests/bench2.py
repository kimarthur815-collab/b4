# old and new version at the size a phone would really draw: time of one picture, and the light work for one step
import sys,asyncio,http.server,threading,functools,os,time,json
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
SP=[[1.2,3.35,1.6,-.03],[139.99,-82.34,1.31,-.05],[-30.2,29.85,4.71,-.05],[19.09,156.2,0,-.05],[1.9,3.5,2.62,-.1]]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
        for D,vd in ((('site_v2',2.49),('site',1.84),('site',2.49)) if len(sys.argv)<2 else ((sys.argv[1],float(sys.argv[2])),)):
            srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/work/maze/'+D)); threading.Thread(target=srv.serve_forever,daemon=True).start(); c=await b.new_context(viewport={'width':412,'height':860},device_scale_factor=vd); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:500])); await pg.add_init_script('window.__still=true;window.__seed=5;window.__lv=0;'); t0=time.time(); await pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); await pg.wait_for_function("window.__ready===true",timeout=280000); boot=time.time()-t0
            r=await pg.evaluate("""async(S)=>{ const g=window.__game,gl=document.getElementById('view').getContext('webgl2'),px=new Uint8Array(4),fin=()=>gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px),O=[]; for(const [x,z,yaw,pitch] of S) for(const to of [0,1]){ g.set({x,z,yaw,pitch,ty:yaw,tp:pitch}); await g.relight(); g.torch(to); g.draw(3); fin(); const t=performance.now(); let r; for(let k=0;k<4;k++){ r=g.draw(3); fin(); } O.push([to?'torch':'plain',Math.round((performance.now()-t)/4),r.calls,r.tris]); }
              const H=g.M.H,all=()=>{ const t=performance.now(); while(g.bake.left()) g.bake.work(20); fin(); return Math.round(performance.now()-t); }; g.app.fresh(); g.app.around(-8,7); const start=all(); let step=0; for(let k=1;k<=6;k++){ g.app.around(-8+k,7); step+=all(); } return {O,lightAtStart:start,lightPerStep:Math.round(step/6)}; }""",SP); print(D,vd,'boot',round(boot,1),json.dumps(r),flush=True); await c.close()
        await b.close()
asyncio.run(main())
