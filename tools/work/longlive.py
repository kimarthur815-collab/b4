# longlive.py : the red-light game in real time with what he remembers: one stands beside him as soon as he speaks, three times. says when which film ran, and how it goes on
import asyncio,sys,time
sys.path.insert(0,'/home/claude/work'); from lib import *
async def main():
    async with async_playwright() as p:
        port=serve(); b=await browser(p); c=await b.new_context(viewport={'width':480,'height':270},locale='ko-KR'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('[e]',str(e)[:400],flush=True)); pg.on('console',lambda m:print('[c]',m.text[:200],flush=True) if m.type in('error','warning') and '404' not in m.text and 'stall' not in m.text else None)
        await pg.add_init_script("window.__test=true;window.__seed=5;localStorage.setItem('b4-dev','1');"); await pg.goto(f'http://127.0.0.1:{port}/index.html#777'); await pg.wait_for_function('window.__ready===true',timeout=280000)
        for _ in range(120):
            if await pg.evaluate("()=>{ const a=window.__game?.app; return !!(a?.came&&!a.G.hold&&a.BO.dressed); }"): break
            await asyncio.sleep(1)
        dev=len(sys.argv)<2 or sys.argv[1]!='plain'
        print(await pg.evaluate("dev=>{ const g=window.__game,app=g.app,HU=app.HU; app.RUN.dev=dev; app.RUN.ring=true; HU.quiet=true; for(const b of [...HU.list]) HU.gone(b,'x'); const F=app.film,s=F.show; window.__ran=[]; F.show=async k=>{ const t=performance.now(); const r=await s(k); window.__ran.push([k,r,F.last,+((performance.now()-t)/1000).toFixed(1)]); return r; }; app.G.hold=true; app.G.bout('long',()=>{ window.__done=1; }); return [app.RUN.dev,F.has('long1')]; }",dev),flush=True); t0=time.time(); last=None
        while time.time()-t0<330:
            s=await pg.evaluate("()=>{ const g=window.__game,app=g.app,U=app.statues,me=g.me; if(U.on&&U.m==='line'&&U.n>2&&!app.film.on){ const A=U.A; Object.assign(me,{x:A.cx+A.dx*1.75,z:A.cz+A.dz*1.75,vx:0,vz:0}); } return [U.on?U.m:'-',U.round,app.film.on,app.G.hold,!!app.G.dark,JSON.stringify(window.__ran),JSON.stringify(app.RUN.head),document.getElementById('say').textContent.slice(0,30),!!window.__done]; }")
            if s!=last: print(round(time.time()-t0,1),s,flush=True); last=s
            if s[0]=='-' and s[8] and not s[3]: break
            if len(sys.argv)>2 and s[2]: await asyncio.sleep(2.5); await pg.screenshot(path=sys.argv[2].replace('.png',f'_{s[1]}.png'))
            await asyncio.sleep(.3)
        await b.close()
asyncio.run(main())
