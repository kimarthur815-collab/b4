# what the first screen does when one of its files never comes: t_net2.py file
import asyncio,sys,time
sys.path.insert(0,'/home/claude/work'); from lib import *
async def main():
    async with async_playwright() as p:
        port=serve(); b=await browser(p)
        for F in sys.argv[1:]:
            c=await b.new_context(viewport={'width':780,'height':360},has_touch=True,is_mobile=True,locale='ko-KR'); pg=await c.new_page(); n=[0]
            async def way(r):
                if r.request.url.split('?')[0].endswith('/'+F): n[0]+=1; await r.abort()
                else: await r.continue_()
            await c.route('**/*',way); await pg.add_init_script('window.__seed=5;'); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await asyncio.sleep(14)
            print(F,'asked',n[0],await pg.evaluate("[document.getElementById('menu').className,document.getElementById('msg').textContent,document.getElementById('go').innerText.replace(/\\n/g,' '),document.getElementById('front').className].join(' | ')")); await pg.screenshot(path=f'/tmp/net_{F}.png'); await c.close()
        await b.close()
asyncio.run(main())
