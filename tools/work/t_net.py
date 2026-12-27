# a phone that loses its network for a moment: t_net.py "mon.json,beat.json" [times each fails] [seconds to wait]
import asyncio,sys,time
sys.path.insert(0,'/home/claude/work'); from lib import *
async def main():
    F=sys.argv[1].split(','); N=int(sys.argv[2]) if len(sys.argv)>2 else 1; S=int(sys.argv[3]) if len(sys.argv)>3 else 60; left={f:N for f in F}
    async with async_playwright() as p:
        port=serve(); b=await browser(p); c=await b.new_context(viewport={'width':480,'height':220},has_touch=True,is_mobile=True,locale='ko-KR',service_workers='block'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('  [e]',str(e)[:200])); pg.on('console',lambda m:print('  [c]',m.type,m.text[:160]) if m.type in('error','warning') and 'stall' not in m.text and 'ERR_FAILED' not in m.text else None)
        async def way(r):
            n=r.request.url.split('?')[0].split('/')[-1]
            if left.get(n,0)>0: left[n]-=1; print('  fails',n,round(time.time()-t)); await r.abort()
            else: await r.continue_()
        await c.route('**/*',way); await pg.add_init_script('window.__seed=5;window.__test=true;'); t=time.time(); await pg.goto(f'http://127.0.0.1:{port}/index.html')
        try: await pg.wait_for_function("window.__ready===true||document.getElementById('menu').classList.contains('broken')",timeout=200000)
        except Exception as e: print('never ready')
        print('ready',round(time.time()-t,1),await pg.evaluate("[!!window.__ready,document.getElementById('msg').textContent]"))
        Q="()=>{ const a=window.__game?.app; if(!a) return null; return {monsters:!!a.came,dressed:!!a.BO.dressed,suit:!!a.BO.suited,boxer:!!a.BO.boxer,sixth:!!a.BO.boxer,box:!!a.box.ready,seek:!!a.seek.ready,beat:!!a.beat.ready,deal:!!a.deal.ready,novel:!!a.novel?.ready,sounds:!!a.snd.halled}; }"
        old=None
        for k in range(S):
            await asyncio.sleep(1); r=await pg.evaluate(Q)
            if r!=old: print(round(time.time()-t),r); old=r
            if r and all(v for k,v in r.items() if k not in('sounds',)): break
        await b.close()
asyncio.run(main())
