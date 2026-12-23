# sc.py out shots.json : every shot = {"at":[x,z,yaw,pitch,torch], "js":"done before the light", "after":"done after the light", "fx":{}}; env LV, SEED
import sys,asyncio,http.server,threading,functools,base64,os,time,cv2,json,numpy as np
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
D=os.environ.get('VDIR','/home/claude/work/maze/site'); srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D)); threading.Thread(target=srv.serve_forever,daemon=True).start()
HELP=open('/home/claude/work/maze/help.js').read()
async def main():
    S=json.load(open(sys.argv[2])) if sys.argv[2].endswith('.json') else json.loads(sys.argv[2])
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']); c=await b.new_context(viewport={'width':int(os.environ.get('VW',412)),'height':int(os.environ.get('VH',860))},device_scale_factor=float(os.environ.get('VD','1.05'))); pg=await c.new_page()
        pg.on('console',lambda m: print('[c]',m.type,m.text[:900]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text else None); pg.on('pageerror',lambda e: print('[e]',str(e)[:900]))
        await pg.add_init_script('window.__still=true;window.__seed='+os.environ.get('SEED','5')+';window.__lv='+os.environ.get('LV','0')+';'+os.environ.get('VPRE','')); await pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); await pg.wait_for_function("window.__ready===true||document.getElementById('msg').textContent.includes('못했')",timeout=280000)
        if not await pg.evaluate('window.__ready===true'): print(await pg.evaluate("document.getElementById('msg').textContent")); return
        await pg.evaluate(HELP); I=[]
        for k,s in enumerate(S):
            t=time.time(); r=await pg.evaluate("""async(s)=>{ const g=window.__game,{M,me,HERE,G,MK,app,car}=g,H=M.H; g.fx(s.fx||{}); g.torch(0); g.flick(1); car.flash=0; let at=s.at; const X={}; if(s.js){ const f=new Function('g','M','me','HERE','G','MK','app','car','H','X','return (async()=>{'+s.js+'})()'); const v=await f(g,M,me,HERE,G,MK,app,car,H,X); if(Array.isArray(v)) at=v; } if(!at) return {none:1}; const [x,z,yaw,pitch,to]=at; g.set({x,z,yaw,pitch,ty:yaw,tp:pitch}); if(!s.dark) await g.relight(); g.torch(to||0); if(s.after){ const f=new Function('g','M','me','HERE','G','MK','app','car','H','X','return (async()=>{'+s.after+'})()'); await f(g,M,me,HERE,G,MK,app,car,H,X); } const r=g.draw(3); r.url=document.getElementById('view').toDataURL('image/jpeg',.95); r.at=[x,z,yaw,pitch].map(v=>+v.toFixed(2)); r.log=G.log.slice(-3); return r }""",s)
            if 'none' in r: print(k,'nothing found'); continue
            d=base64.b64decode(r.pop('url').split(',')[1]); open(f'{sys.argv[1]}_{k}.jpg','wb').write(d); i=cv2.imdecode(np.frombuffer(d,'u1'),1); I.append(i); print(k,r['at'],{q:r[q] for q in('calls','tris','mirror','expo','err')},r['log'],round(time.time()-t,1),'s',flush=True)
        n=int(os.environ.get('VC','4'))
        for s in range(0,len(I),n): cv2.imwrite(f'{sys.argv[1]}_s{s//n}.jpg',np.hstack(I[s:s+n]),[1,93])
        await b.close()
asyncio.run(main())
