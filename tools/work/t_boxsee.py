# the ring a few seconds after it begins: t_boxsee.py W H name who
import asyncio,sys
from lib import *
async def main():
    port=serve(); W,H,name,who=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,has_touch=True,is_mobile=True,locale='ko-KR'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('E',str(e)[:300]))
        await pg.add_init_script("window.__seed=48213;window.__sn=256;window.__test=true;"); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function("window.__ready===true",timeout=200000); await pg.evaluate("()=>{ __game.later(); }"); await pg.wait_for_function("(()=>{ const a=__game.app; return __game.BO.dressed&&a.card.ready&&a.novel?.ready&&a.beat.ready&&a.deal.ready&&a.seek.ready&&a.box.ready; })()",timeout=200000)
        await pg.evaluate("w=>{ const g=__game; g.G.hold=true; g.app.release(); g.G.bout(w,()=>{ for(const b of [...g.HU.list]) g.HU.gone(b,'t'); }); }",who); await pg.wait_for_function("()=>!!__game.G.quit&&!__game.G.dark",timeout=90000)
        for k in range(int(sys.argv[5]) if len(sys.argv)>5 else 4): await pg.wait_for_timeout(2500); await pg.screenshot(path=f'/tmp/lay/{name}_{k}.png',timeout=90000)
        await b.close()
asyncio.run(main())
