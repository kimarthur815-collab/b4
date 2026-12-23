import asyncio,http.server,threading,functools,base64,time,cv2,numpy as np
from playwright.async_api import async_playwright
hits=[]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): hits.append((round(time.time()-T0,1),s.path))
T0=time.time(); srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/tmp/bsite4')); threading.Thread(target=srv.serve_forever,daemon=True).start()
PRE="""window.__still=true;window.__seed=5;window.__lv=0; window.__fake={COMPRESSED_RGBA_ASTC_4x4_KHR:0x8E8C,COMPRESSED_RGBA_ASTC_6x6_KHR:0x8E8C,COMPRESSED_RGBA_ASTC_8x8_KHR:0x8E8C}; const g0=HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext=function(...a){ const g=g0.apply(this,a); if(g&&g.getExtension) g.getExtension('EXT_texture_compression_bptc'); return g; };"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']); c=await b.new_context(viewport={'width':860,'height':412},device_scale_factor=1); pg=await c.new_page(); pg.on('console',lambda m: print('[c]',m.type,m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text else None); pg.on('pageerror',lambda e: print('[e]',str(e)[:300]))
        await pg.add_init_script(PRE); t=time.time(); await pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); await pg.wait_for_function('window.__ready===true',timeout=280000); print('boot',round(time.time()-t,1))
        J='''()=>{ const g=window.__game; g.set({x:3.6,z:3.2,yaw:1.9,pitch:-.1}); const r=g.draw(1); return [document.getElementById('view').toDataURL('image/jpeg',.94),r] }'''; I=[]
        d,r=await pg.evaluate(J); print('half',r); I.append(d); t=time.time(); await pg.evaluate('()=>window.__game.later()'); print('full size after',round(time.time()-t,1),'s'); d,r=await pg.evaluate(J); print('full',r); I.append(d); print('base levels',await pg.evaluate("Object.entries(window.__game.TX).map(([k,e])=>k+':'+(e.f||0)+'/'+e.i.l).join(' ')")); 
        # each of the five, close by, as a phone would draw them
        for w,d in (('long',2.6),('cover',2.2),('crawler',2.0),('guard',2.2),('woman',2.0)):
            u=await pg.evaluate('''async([w,d])=>{ const g=window.__game,{HU,G,me}=g; HU.clear(); HU.mode='off'; g.set({x:1.2,z:3.35,yaw:1.6,ty:1.6,pitch:-.05,tp:-.05}); g.look(); G.step(.05); const b=HU.born(w,1.2+d,3.2,-1.55); b.called=true; for(let k=0;k<6;k++){ g.look(); G.step(.05); } const r=g.draw(3); return [document.getElementById('view').toDataURL('image/jpeg',.94),r]; }''',[w,d]); print(w,u[1]); I.append(u[0])
        cv2.imwrite('z1.jpg',np.vstack([np.hstack([cv2.resize(cv2.imdecode(np.frombuffer(base64.b64decode(d.split(',')[1]),'u1'),1),(860,412),interpolation=cv2.INTER_AREA) for d in (I+[I[0]])[k:k+2]]) for k in (0,2,4,6)]),[1,93]); print([h for h in hits if 'x/' in h[1] or 'd/' in h[1]]); await b.close()
asyncio.run(main())
