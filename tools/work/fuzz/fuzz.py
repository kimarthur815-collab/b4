# fuzz.py '{"rs":1,"sec":600,"touch":1}' ... : a browser of its own, the real game with a clock of its own, and somebody who presses everything
import asyncio,sys,json,time
sys.path.insert(0,'/home/claude/work'); from lib import *
async def main():
    async with async_playwright() as p:
        port=serve(os.environ.get('ROOT','/home/claude/b4-no-exit')); b=await browser(p)
        for a in sys.argv[1:]:
            P=json.loads(a); W,H=(780,360) if P.get('touch') else (960,540)
            c=await b.new_context(viewport={'width':W,'height':H},has_touch=bool(P.get('touch')),is_mobile=bool(P.get('touch')),locale='ko-KR'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('  [pageerror]',str(e)[:300])); pg.on('console',lambda m:print('  [log]',m.text[:900]) if m.text.startswith('LEAVES') else None)
            await pg.add_init_script(open('/home/claude/work/fuzz/vt.js').read()+f"window.__seed={P.get('seed',7)};window.__test=true;window.__lv={P.get('lv',0)};"); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function('window.__ready===true',timeout=280000); t=time.time()
            try: r=await pg.evaluate('P=>('+open('/home/claude/work/fuzz/monkey.js').read()+')(P)',P); print('---',a,'real',round(time.time()-t),'s'); print(' ',json.dumps({k:v for k,v in r.items() if k!='bad'},ensure_ascii=False))
            except Exception as e: print('---',a,'BROKE',str(e)[:200]); sys.stdout.flush(); await c.close(); continue
            for x in r['bad']: print('   *',' | '.join(map(str,x)))
            sys.stdout.flush(); await c.close()
        await b.close()
asyncio.run(main())
