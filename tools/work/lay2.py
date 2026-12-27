# the words of the games one plays when caught, on every size of screen: lay2.py [novel|deal|rest] WxH ...
import asyncio,sys,os,re
sys.path.insert(0,'/home/claude/work'); from lib import *
CHECK=re.search(r'CHECK=r"""(.*?)"""',open('/home/claude/work/lay.py').read(),re.S).group(1)
async def main():
    os.makedirs('/tmp/lay',exist_ok=True); what=sys.argv[1]; S=[tuple(map(int,a.split('x'))) for a in sys.argv[2:]]
    async with async_playwright() as p:
        port=serve(); b=await browser(p)
        for (W,H) in S:
            touch=min(W,H)<800; c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,has_touch=touch,is_mobile=touch,locale='ko-KR'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('  [e]',str(e)[:200]))
            await pg.add_init_script("window.__seed=5;window.__test=true;{ const p=WebGL2RenderingContext.prototype; window.__stub=()=>{ for(const k of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','blitFramebuffer','generateMipmap']) p[k]=function(){}; }; }"); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function('window.__ready===true',timeout=280000)
            await pg.evaluate("async()=>{ window.__stub(); const a=window.__game.app; for(let i=0;i<2400&&!(a.came&&a.BO.dressed&&!a.G.hold);i++) await new Promise(r=>setTimeout(r,50)); a.HU.quiet=true; a.HU.none=true; for(const b of [...a.HU.list]) a.HU.gone(b,'x'); await a.hidden(); a.film.has=()=>false; }"); print(f'== {W}x{H}',flush=True); seen=set()
            async def look(n,shot=True,wait=0):
                if wait: await pg.wait_for_timeout(wait)
                r=await pg.evaluate(CHECK,n)
                if shot: await pg.screenshot(path=f'/tmp/lay/{W}x{H}_{n}.png',timeout=90000)
                for x in r:
                    k=(x[0],re.sub(r'\d+','',str(x[1]))[:22]); 
                    if k in seen: continue
                    seen.add(k); print(f'  {W}x{H} {n}:',' | '.join(map(str,x)))
            if what=='novel':
                for good in ((True,) if os.environ.get('ONE') else (True,False)):
                    await pg.evaluate("()=>{ const a=window.__game.app; a.G.hold=true; window.__done=0; a.novel.play().then(h=>{ window.__done=h||1; a.G.hold=false; }); }"); asks=0; best=0; tag='good' if good else 'bad'
                    for k in range(900):
                        if await pg.evaluate("window.__done"): break
                        st=await pg.evaluate("()=>{ const e=document.getElementById('novel')||document.querySelector('.novel'); if(!e) return null; const s=e.querySelector('.say'), P=e.querySelector('.pick'); return {id:e.id,len:s?s.textContent.length:0,done:e.querySelector('.more')?.classList.contains('on'),pick:P&&P.classList.contains('on')?P.children.length:0}; }")
                        if not st: await asyncio.sleep(.1); continue
                        if st['pick']:
                            asks+=1; await look(f'{tag}_ask{asks}',True,700)
                            if os.environ.get('ASKS') and asks>=int(os.environ['ASKS']): break
                            await pg.evaluate("g=>{ const P=document.querySelector('#novel .pick'); const L=[...P.children]; const T=window.__game.app.novel; (window.__pick?window.__pick(L,g):L[g?0:L.length-1]).click(); }",good); await asyncio.sleep(.8); continue
                        if st['done'] and st['len']>best: best=st['len']; await look(f'{tag}_long',True)
                        elif st['done'] and k%5==0: await look(f'{tag}_line',False)
                        await pg.evaluate("()=>{ const e=document.getElementById('novel')||document.querySelector('.novel'); const r=e.getBoundingClientRect(); const t=document.elementFromPoint(r.x+r.width*.5,r.y+r.height*.45); t&&t.click(); }"); await asyncio.sleep(.09)
                    print('  ends',await pg.evaluate("window.__done"),'asks',asks); await pg.wait_for_timeout(500)
            if what=='rest':
                J=lambda s: pg.evaluate("()=>{ const g=window.__game,a=g.app,G=a.G,$=i=>document.getElementById(i); "+s+" }")
                await J("G.hold=true; G.bout('crawler',()=>{});"); await pg.wait_for_function("window.__game.app.beat.on&&window.__game.app.beat.m==='play'",timeout=60000); await look('beat',True,900); await J("a.beat.r_(false);"); await pg.wait_for_function("!window.__game.app.G.hold",timeout=60000); await pg.wait_for_timeout(600)
                await J("G.hold=true; G.bout('long',()=>{});"); await pg.wait_for_function("window.__game.app.statues.on&&window.__game.app.statues.m==='line'",timeout=60000); await look('flower',True,2300); await J("a.statues.r(false);"); await pg.wait_for_function("!window.__game.app.G.hold",timeout=60000); await pg.wait_for_timeout(600)
                await J("G.hold=true; G.bout('boxer',()=>{});"); await pg.wait_for_function("window.__game.app.box.on&&!window.__game.app.G.dark",timeout=60000); await look('box',True,5000); await J("a.box.opt.end(false);"); await pg.wait_for_function("!window.__game.app.G.hold",timeout=60000); await pg.wait_for_timeout(600)
                await J("G.hold=true; G.bout('guard',()=>{});"); await pg.wait_for_function("window.__game.app.seek.on&&window.__game.app.seek.m==='go'",timeout=60000); await look('seek',True,900); await J("a.seek.r(false);"); await pg.wait_for_function("!window.__game.app.G.hold",timeout=60000)
            await c.close()
        await b.close()
asyncio.run(main())
