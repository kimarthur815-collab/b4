# run.py open W H dpr touch [still|test|live]   |   run.py js file.js [shot.png]
import asyncio,sys,time,json,os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333')
        if sys.argv[1]=='open':
            W,H,D,T=int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5]=='1'; mode=sys.argv[6] if len(sys.argv)>6 else 'still'; url=sys.argv[7] if len(sys.argv)>7 else 'http://127.0.0.1:8101/index.html'
            for c in b.contexts[1:]: await c.close()
            c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:900])); pg.on('console',lambda m: print('[c]',m.type,m.text[:400]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text else None)
            await pg.add_init_script('window.__seed=5;'+os.environ.get('EXTRA','')+{'still':'window.__still=true;','test':'window.__test=true;','live':''}[mode]); t=time.time(); await pg.goto(url); 
            if mode!='live': await pg.wait_for_function("window.__ready===true||/못했|않아요/.test(document.body.textContent)",timeout=280000)
            print('ready',round(time.time()-t,1)); 
            # the context would go with this connection: keep it alive
            open('/tmp/run.alive','w').write('1')

            while os.path.exists('/tmp/run.alive'): await asyncio.sleep(.5)
            return
        pg=None
        for c in b.contexts:
            for q in c.pages:
                if '8101' in q.url or '810' in q.url: pg=q
        r=await pg.evaluate(open(sys.argv[2]).read()) if sys.argv[2]!='-' else None
        if r is not None: print(json.dumps(r,ensure_ascii=False)[:6000])
        if len(sys.argv)>3: await pg.screenshot(path=sys.argv[3],timeout=90000)
asyncio.run(main())
