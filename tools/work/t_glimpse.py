# the first meeting: a picture of every step of the flash, with slow clocks. t_glimpse.py W H dpr touch name
import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,D,T,name=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]=='1',sys.argv[5]
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T,locale='ko-KR'); pg=await c.new_page(); bad=[]; pg.on('pageerror',lambda e: bad.append(str(e)[:400])); pg.on('console',lambda m: bad.append(m.text[:200]) if m.type=='error' and '404' not in m.text else None)
        await pg.route('**/empty.html',lambda r: r.fulfill(body='<!doctype html><html lang=ko><head><meta charset=utf-8><style>html,body{margin:0;height:100%;background:#000;overflow:hidden}#stage{position:fixed;inset:0;container-type:size}</style></head><body><main id=stage></main></body></html>',content_type='text/html'))
        await pg.add_init_script("{ const st=window.setTimeout.bind(window); window.__k=.05; window.setTimeout=(f,t,...a)=>st(f,(t||0)*window.__k,...a); }"); await pg.goto(f'http://127.0.0.1:{port}/empty.html')
        await pg.evaluate("async()=>{ const {novel}=await import('/m/novel.js'); window.N=novel({}); N.play().then(h=>window.__h=h); }"); t0=time.time(); last=''; n=0; seen=[]
        while time.time()-t0<50:
            s=await pg.evaluate("()=>{ const e=document.querySelector('#novel'); if(!e) return null; const s=e.querySelector('.say').textContent, on=e.querySelector('.real.on'), i=on?[...on.querySelectorAll('img')].find(i=>i.style.opacity==='1')?.dataset.n:''; if(s==='눈이 마주쳤다.') window.__k=6; return [s,e.querySelector('.more').classList.contains('on'),i,e.querySelector('.dark').style.opacity,window.__k]; }")
            if s and s[2]=='stand' and s[3]=='0' and 'x' not in seen: seen.append('x'); print('the glimpse is there',s); await pg.screenshot(path=f'/tmp/lay/{name}_flash.png',timeout=30000); await pg.evaluate("window.__k=.05")
            if s and s[0].startswith('……어?') and s[1]: await asyncio.sleep(.6); await pg.screenshot(path=f'/tmp/lay/{name}_line.png',timeout=30000); print('line',s); break
            if s and s[1] and s[0]!=last: last=s[0]; seen.append(last); await pg.evaluate("document.querySelector('#novel').click()")
            await asyncio.sleep(.03)
        print(seen[-4:],'problems',bad[:4],round(time.time()-t0,1)); await b.close()
asyncio.run(main())
