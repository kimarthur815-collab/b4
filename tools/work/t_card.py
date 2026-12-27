# the page that comes when one is caught, and the hands: t_card.py W H dpr touch name [who,...]
import asyncio,sys,time
sys.path.insert(0,'/home/claude/work'); from lib import *
async def main():
    W,H,D,T,name=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]=='1',sys.argv[5]; who=(sys.argv[6] if len(sys.argv)>6 else 'long,cover,crawler,guard,woman,boxer,1,2,3').split(',')
    async with async_playwright() as p:
        port=serve(); b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T,locale='ko-KR'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('[e]',str(e)[:400])); pg.on('console',lambda m:print('[c]',m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text else None)
        await pg.add_init_script("window.__seed=5;window.__still=true;"); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function('window.__ready===true',timeout=280000); await pg.evaluate("async()=>{ const a=window.__game.app; await a.card.load(); await document.fonts.load('20px Card','긴 a'); }")
        for n in who:
            await pg.evaluate("n=>{ const a=window.__game.app; window.__p=/^[0-9]$/.test(n)?a.card.hands(+n):a.card.show(n); }",n); await asyncio.sleep(1.9); await pg.screenshot(path=f'/tmp/lay/{name}_{n}.png',timeout=90000); await pg.evaluate('async()=>{ await window.__p; }')
        await b.close()
asyncio.run(main())
