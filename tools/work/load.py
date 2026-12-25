import asyncio,sys
sys.path.insert(0,'/home/claude/work'); from lib import *
async def main():
    port=serve()
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':240,'height':120}); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:1200])); pg.on('console',lambda m: print('[c]',m.type,m.text[:800]) if m.type!='log' and 'stall' not in m.text else None); pg.on('requestfailed',lambda r: print('[f]',r.url[:120],r.failure))
        await pg.add_init_script("window.__still=true;window.__seed=5;window.__lv=2;window.__sn=64;"); await pg.goto(f'http://127.0.0.1:{port}/index.html')
        for k in range(25):
            await pg.wait_for_timeout(1000)
            if await pg.evaluate('window.__ready===true'): print('ready',k); break
        print(await pg.evaluate("document.getElementById('msg').textContent")); await b.close()
asyncio.run(main())
