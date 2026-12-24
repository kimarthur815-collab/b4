# filmtest.py who W H touch out.jpg "t1,t2,…" [skipAt] : is caught by who in the hidden game and photographs what follows
import asyncio,sys,time,json,cv2,numpy as np
from playwright.async_api import async_playwright
who,W,H,T,out,times=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]=='1',sys.argv[5],[float(v) for v in sys.argv[6].split(',')]; skip=float(sys.argv[7]) if len(sys.argv)>7 else None
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); 
        for c in b.contexts[1:]: await c.close()
        c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:500])); pg.on('console',lambda m: print('[c]',m.type,m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text else None)
        async def give(r):
            import os; w=r.request.url.split('/')[-1].split('.')[0];
            if not os.path.exists(f'/tmp/{w}.webm'): await r.abort(); return
            await r.fulfill(body=open(f'/tmp/{w}.webm','rb').read(),content_type='video/webm')
        await pg.route('**/d/film/*.mp4',give); await pg.add_init_script('window.__seed=undefined;window.__test=true;'); await pg.goto('http://127.0.0.1:8101/index.html#4444'); await pg.wait_for_function('window.__ready===true',timeout=280000)
        st="()=>{ const g=window.__game,app=g.app,X=app.box; const v=document.querySelector('#reel video'); return {t:+app.G.t.toFixed(1),hold:app.G.hold,dark:app.G.dark,floor:document.getElementById('floor').className,box:X.on?X.mode:'-',ready:!!X.ready,film:app.film.on,last:app.film.last,vt:v&&+v.currentTime.toFixed(2),hint:document.querySelector('#reel p')?.className+':'+document.querySelector('#reel p')?.textContent,ring:app.RUN.ring}; }"
        for i in range(90):
            s=await pg.evaluate(st)
            if s['ready'] and not s['hold']: break
            await asyncio.sleep(1)
        print('start',s); await pg.mouse.click(5,5) if not T else await pg.touchscreen.tap(5,5)
        await pg.evaluate("w=>{ const g=window.__game,app=g.app,HU=app.HU,me=g.me; HU.quiet=true; for(const b of [...HU.list]) HU.gone(b,'x'); const b=HU.born(w,me.x+Math.sin(me.yaw)*1.2,me.z-Math.cos(me.yaw)*1.2,me.yaw+Math.PI); b.mode=w==='guard'?'chase':'hunt'; b.last=[me.x,me.z]; b.ba=[b.yaw,0]; HU.grab(b); }",who)
        t0=time.time(); f0=None; V=[]; last=None; k=0; done=False
        while time.time()-t0<200:
            s=await pg.evaluate(st); q=(s['film'],s['floor'],s['box'],s['hint'])
            if q!=last: last=q; print(round(time.time()-t0,1),s)
            if s['film'] and f0 is None and s['vt']: f0=time.time()-s['vt']
            if f0 and k<len(times) and time.time()-f0>=times[k]: im=await pg.screenshot(type='jpeg',quality=90); V.append(cv2.imdecode(np.frombuffer(im,np.uint8),1)); k+=1
            if f0 and skip and not done and time.time()-f0>=skip: done=True; print('press'); await (pg.touchscreen.tap(W/2,H/2) if T else pg.keyboard.press('Space'))
            if s['box'] in('fight','bell','walk') or (k>=len(times) and not s['film'] and s['box']!='-'): break
            await asyncio.sleep(.05)
        im=await pg.screenshot(type='jpeg',quality=90); V.append(cv2.imdecode(np.frombuffer(im,np.uint8),1)); print(await pg.evaluate(st)); w=640; V=[cv2.resize(v,(w,round(w*v.shape[0]/v.shape[1])),interpolation=cv2.INTER_AREA) for v in V]
        while len(V)%3: V.append(np.zeros_like(V[0]))
        cv2.imwrite(out,np.vstack([np.hstack(V[i:i+3]) for i in range(0,len(V),3)]),[1,90]); await c.close()
asyncio.run(main())
