import asyncio,sys
from lib import *
async def main():
    port=serve()
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':667,'height':325},device_scale_factor=2,has_touch=True,is_mobile=True,locale='ko-KR'); pg=await c.new_page(); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function("document.getElementById('menu').classList.contains('on')",timeout=60000); await pg.tap('[data-id=set]'); 
        for k in (0,1,2):
            await pg.tap(f'[data-set=hard] button[data-v="{k}"]'); await pg.wait_for_timeout(300); await pg.screenshot(path=f'shots/st_{k}.png',clip={'x':320,'y':100,'width':347,'height':90},timeout=90000)
        await b.close()
asyncio.run(main())
