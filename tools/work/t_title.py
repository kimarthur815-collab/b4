# the first screen as it comes up: t_title.py W H dpr touch name [portrait]
import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,D,T,name=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]=='1',sys.argv[5]
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page()
        pg.on('console',lambda m: print('[c]',m.type,m.text[:400]) if m.type in('error','warning') and 'stall' not in m.text else None); pg.on('pageerror',lambda e: print('[e]',str(e)[:900]))
        pre=sys.argv[6] if len(sys.argv)>6 else ''
        await pg.add_init_script('window.__seed=48213;'+pre); t=time.time(); await pg.goto(f'http://127.0.0.1:{port}/index.html')
        for k,ms in enumerate([900,1500,2500]):
            await pg.wait_for_timeout(ms); await pg.screenshot(path=f'shots/{name}_{k}.png',timeout=90000); print(k,round(time.time()-t,1),await pg.evaluate("document.getElementById('go').innerText"))
        await pg.wait_for_function("!document.querySelector('#go small.k')&&document.getElementById('menu').classList.contains('on')",timeout=280000); print('ready',round(time.time()-t,1)); await pg.wait_for_timeout(1500); await pg.screenshot(path=f'shots/{name}_ready.png',timeout=90000)
        for q in ['help','num','made']:
            await pg.evaluate(f"document.querySelector('[data-id={q}]').click()"); await pg.wait_for_timeout(2600); await pg.screenshot(path=f'shots/{name}_{q}.png',timeout=90000)
            if q=='num': await pg.evaluate("document.getElementById('other').click()"); await pg.wait_for_timeout(600); await pg.screenshot(path=f'shots/{name}_pad.png',timeout=90000)
        await b.close()
asyncio.run(main())
