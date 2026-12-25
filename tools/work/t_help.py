# the page that says what it is about: t_help.py name W H dpr touch [W H dpr touch ...]
import asyncio,sys
from lib import *
async def main():
    port=serve(); name=sys.argv[1]; A=sys.argv[2:]; S=[A[k:k+4] for k in range(0,len(A),4)]
    async with async_playwright() as p:
        b=await browser(p)
        for n,(W,H,D,T) in enumerate(S):
            T=T=='1'; c=await b.new_context(viewport={'width':int(W),'height':int(H)},device_scale_factor=float(D),has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:900]))
            await pg.add_init_script('window.__seed=48213;'); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function("document.getElementById('menu').classList.contains('on')",timeout=280000); await pg.wait_for_timeout(700); await pg.screenshot(path=f'shots/{name}{n}_first.png',timeout=90000)
            await pg.evaluate("document.querySelector('[data-id=help]').click()"); await pg.wait_for_timeout(1500)
            for q in ['goal','how','foes']:
                await pg.evaluate(f"document.querySelector('[data-tab={q}]').click()"); await pg.wait_for_timeout(500); await pg.screenshot(path=f'shots/{name}{n}_{q}.png',timeout=90000)
                print(W,H,q,await pg.evaluate("(()=>{ const P=document.getElementById('page').getBoundingClientRect(), t=document.getElementById('tabs').getBoundingClientRect(), S=document.getElementById('stage').getBoundingClientRect(); return ['page',P.top|0,P.bottom|0,'tabs top',t.top|0,'stage',S.width|0,S.height|0]; })()"))
            await c.close()
        await b.close()
asyncio.run(main())
