import asyncio,sys,os
sys.path.insert(0,'/home/claude/work'); from lib import *
async def main():
    async with async_playwright() as p:
        port=serve('/home/claude/b4'); b=await browser(p); c=await b.new_context(viewport={'width':240,'height':120}); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:600],flush=True)); pg.on('console',lambda m: print('[c]',m.type,m.text[:600],flush=True) if m.type in('error','warning') else None)
        await pg.add_init_script(f"window.__still=true;window.__seed=5;window.__lv={sys.argv[1]};window.__sn=64;"); await pg.goto(f'http://127.0.0.1:{port}/index.html')
        for k in range(20):
            await pg.wait_for_timeout(1000); r=await pg.evaluate("[window.__ready,document.getElementById('msg').textContent]"); 
            if r[0] or r[1]: break
        print(r); await b.close()
asyncio.run(main())
