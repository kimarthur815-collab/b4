import asyncio,sys,os
sys.path.insert(0,'/home/claude/work'); from lib import *
async def main():
    async with async_playwright() as p:
        port=serve(os.environ.get('ROOT','/home/claude/b4')); b=await browser(p); c=await b.new_context(viewport={'width':240,'height':120},has_touch=True,is_mobile=True); pg=await c.new_page(); pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); await pg.add_init_script(f"window.__still=true;window.__seed={os.environ.get('SEED','48213')};window.__sn=64;"); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function('window.__ready===true',timeout=280000)
        await pg.evaluate("s=>{ window.__ride=s; }",open('/home/claude/work/sim/ride.js').read()); await pg.evaluate("m=>{ window.__P={mode:m,sec:600}; const a=window.__game.app; a.came=true; a.RUN.ring=true; }",sys.argv[1] if len(sys.argv)>1 else 'off'); r=await pg.evaluate(open('/home/claude/work/sim/talk.js').read())
        for x in r['out']: print('  ',' | '.join(map(str,x))[:260])
        await b.close()
asyncio.run(main())
