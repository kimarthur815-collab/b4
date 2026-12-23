# sim.py port file.js JSON [n browsers]: a page of its own without pictures, W H small
import asyncio,sys,json,time
sys.path.insert(0,'/home/claude/work'); from lib import *
async def main():
    async with async_playwright() as p:
        port=serve(os.environ.get('ROOT','/home/claude/b4-no-exit')); b=await browser(p); c=await b.new_context(viewport={'width':240,'height':120}); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:900])); pg.on('console',lambda m: print('[c]',m.type,m.text[:400]) if m.type in('error',) and '404' not in m.text else None)
        await pg.add_init_script(f"window.__still=true;window.__seed={os.environ.get('SEED','5')};window.__lv={os.environ.get('LV','0')};window.__sn=64;"); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function("window.__ready===true",timeout=280000)
        for a in sys.argv[2:]:
            t=time.time(); await pg.evaluate('window.__P='+a); r=await pg.evaluate(open(sys.argv[1]).read()); print('---',a,round(time.time()-t,1))
            if isinstance(r,dict) and 'out' in r:
                print('ms',r.get('ms'))
                for x in r['out']: print('  ',' | '.join(map(str,x)) if isinstance(x,list) else json.dumps(x,ensure_ascii=False))
            else: print(json.dumps(r,ensure_ascii=False)[:9000])
        await b.close()
asyncio.run(main())
