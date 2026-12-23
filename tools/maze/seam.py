# is the light of a place the same when one has walked there and when one starts there?
import sys,asyncio,http.server,threading,functools,base64,os,cv2,json,numpy as np
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
D=os.environ.get('VDIR','/home/claude/work/maze/site'); srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D)); threading.Thread(target=srv.serve_forever,daemon=True).start()
JS="""async([x0,z0,x1,z1,yaw,pitch])=>{ const g=window.__game,{me,app,bake,M}=g,H=M.H; const go=(x,z)=>{ g.set({x,z,yaw,pitch,ty:yaw,tp:pitch}); app.around(Math.floor(x/H),Math.floor(z/H)); while(bake.left()) bake.work(20); }; const n=Math.ceil(Math.hypot(x1-x0,z1-z0)/2); for(let k=0;k<=n;k++) go(x0+(x1-x0)*k/n,z0+(z1-z0)*k/n); const shot=()=>{ const r=g.draw(3); return document.getElementById('view').toDataURL('image/jpeg',.95); }; const A=shot(); app.fresh(); go(x1,z1); const B=shot(); return [A,B]; }"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']); c=await b.new_context(viewport={'width':412,'height':860},device_scale_factor=.8); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:500])); await pg.add_init_script('window.__still=true;window.__seed=5;window.__lv=0;'+os.environ.get('VPRE','')); await pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); await pg.wait_for_function("window.__ready===true",timeout=280000); I=[]
        for q in json.loads(sys.argv[1]):
            r=await pg.evaluate(JS,q); A,B=[cv2.imdecode(np.frombuffer(base64.b64decode(k.split(',')[1]),'u1'),1) for k in r]; d=np.abs(cv2.GaussianBlur(A,(0,0),3).astype('i4')-cv2.GaussianBlur(B,(0,0),3)); print(q,'mean difference',round(d.mean(),2),'largest',d.max(),flush=True); I+=[A,B]
        cv2.imwrite('v1.jpg',np.hstack(I),[1,90]); await b.close()
asyncio.run(main())
