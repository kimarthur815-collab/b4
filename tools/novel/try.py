# plays the scene in a browser and takes pictures of it: try.py out.jpg W H dpr touch choice cols "seconds after the start or words to wait for"
import asyncio,os,sys,time,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    out,W,H,D,T,pick,C=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5]=='1',int(sys.argv[6]),int(sys.argv[7]); V=[]; bad=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required','--use-angle=swiftshader','--enable-unsafe-swiftshader']); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T); pg=await c.new_page(); pg.on('pageerror',lambda e:bad.append(str(e)[:500])); pg.on('console',lambda m:bad.append(m.text[:300]) if m.type in('error','warning') else None)
        await pg.goto('file:///home/claude/vn/out/novel.html'); t0=time.time()
        async def tap(): 
            if T: await pg.touchscreen.tap(W*.5,H*.86)
            else: await pg.keyboard.press('Space')
        async def shot(n):
            d=await pg.screenshot(type='jpeg',quality=93); a=cv2.imdecode(np.frombuffer(d,np.uint8),1); V.append((n,a))
            if os.environ.get('KEEP') and n in os.environ['KEEP'].split(','): open(out[:-4]+'_'+n+'.jpg','wb').write(d)
        await (pg.tap('#go') if T else pg.click('#go')); await pg.wait_for_function("window.__novel.on&&document.querySelector('#novel.open')",timeout=60000); await pg.wait_for_timeout(2900); await shot('place')
        last=''
        async def line(n,late=0): # waits until another line stands there in full
            nonlocal last
            try: await pg.wait_for_function("t=>{ const p=document.querySelector('#novel .say'); return document.querySelector('#novel .more.on')&&p&&p.textContent&&p.textContent!==t; }",arg=last,timeout=40000)
            except Exception: print('stopped at',n,await pg.evaluate("[document.querySelector('#novel').className,document.querySelector('#novel .say')?.textContent,JSON.stringify(__novel.state())]"),bad[:4]); raise
            last=await pg.evaluate("document.querySelector('#novel .say').textContent"); await pg.wait_for_timeout(200+late); await shot(n)
        try:
            for k,l in(('1',0),('2',500),('3',0),('4',0)): await line(k,l); await tap()
            await line('q'); await pg.wait_for_function("document.querySelector('#novel .pick.on button')",timeout=20000); await pg.wait_for_timeout(700); await shot('ask'); B=(await pg.query_selector_all('#novel .pick button'))[pick]; await (B.tap() if T else B.click()); await pg.wait_for_timeout(1700); await shot('love')
            await line('a1'); await tap(); await line('a2',900); await tap(); await line('b'); await tap(); await pg.wait_for_function("document.querySelector('#novel .real.on')",timeout=20000); await shot('real'); await line('end',300); await pg.wait_for_timeout(3600); await shot('runs'); print(await pg.evaluate('JSON.stringify(window.__novel.state())')); await tap(); await pg.wait_for_function("!window.__novel.on",timeout=20000); print('over after',round(time.time()-t0,1),'s','problems',bad[:5])
        except Exception as e: print('E',str(e)[:200])
        await b.close()
    h=V[0][1].shape[0]; w=V[0][1].shape[1]; s=(2560//C)/w; V=[cv2.resize(a,(2560//C,round(h*s)),interpolation=cv2.INTER_AREA) for _,a in V]
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite(out,np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,90])
asyncio.run(main())
