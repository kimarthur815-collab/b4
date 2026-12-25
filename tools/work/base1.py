# how the current screens look: cover while loading, cover when ready, then in the game
import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,touch,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]=='1',sys.argv[4]
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=float(sys.argv[5]) if len(sys.argv)>5 else 1,has_touch=touch,is_mobile=touch,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page()
        pg.on('console',lambda m: print('[c]',m.type,m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text else None); pg.on('pageerror',lambda e: print('[e]',str(e)[:500]))
        await pg.add_init_script('window.__seed=5;'); t=time.time(); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_timeout(700); await pg.screenshot(path=f'shots/{name}_load.png',timeout=90000)
        await pg.wait_for_function("document.getElementById('cover').classList.contains('ready')||document.getElementById('msg').textContent.includes('못했')",timeout=280000); print('ready',round(time.time()-t,1),await pg.evaluate("document.getElementById('msg').textContent")); await pg.wait_for_timeout(300); await pg.screenshot(path=f'shots/{name}_ready.png',timeout=90000)
        await b.close()
asyncio.run(main())
