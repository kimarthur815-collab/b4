# really caught, by each of two: grip, page with the clarinet, then his game. ROOT=folder t_seize.py who tap(s after the page)
import asyncio,sys,time
sys.path.insert(0,'/home/claude/work'); from lib import *
async def main():
    who,tap=sys.argv[1],float(sys.argv[2])
    async with async_playwright() as p:
        port=serve(); b=await browser(p); c=await b.new_context(viewport={'width':300,'height':160},has_touch=True,is_mobile=True,locale='ko-KR'); pg=await c.new_page(); bad=[]; pg.on('pageerror',lambda e:bad.append('[e] '+str(e)[:400])); pg.on('console',lambda m:bad.append(m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None)
        await pg.add_init_script("window.__seed=5;window.__test=true;window.__sn=64;"); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=pg.evaluate
        await pg.wait_for_function('window.__ready===true',timeout=200000); await J("()=>{ const g=__game,a=g.app; g.later?.(); a.snd.wake(); a.snd.voices(); a.secret; }"); await pg.wait_for_function("(w=>{ const a=__game.app; return a.snd.spoken&&__game.BO.dressed===true; })()",timeout=200000); await J("async()=>{ const a=__game.app; await a.card.load(); }"); 
        for _ in range(200):
            if await J("w=>!!__game.app.G.plays(w)",who): break
            await J("()=>{ __game.app.hidden?.(); }"); await asyncio.sleep(.5)
        print('his game is there:',await J("w=>!!__game.app.G.plays(w)",who))
        await J("""w=>{ const a=__game.app, s=a.snd, L=window.__L=[], t0=performance.now(), at=()=>+((performance.now()-t0)/1000).toFixed(1); const log=(k,v)=>{ if(L.length&&L.at(-1)[1]===k&&L.at(-1)[2]===v) return; L.push([at(),k,v]); };
          const P=s.page; s.page=()=>{ const e=P(); log('clarinet',!!e); return e&&(()=>{ log('dies away',1); e(); }); }; const X=a.G.plays(w), B=X.bout.bind(X); X.bout=(...q)=>{ log('his game begins',w); return B(...q); };
          a.past.has=()=>false; const me=__game.me, HU=a.HU; HU.safe=HU.tame=HU.none=false; for(const b of [...HU.list]) HU.gone(b,'x'); const y=me.yaw,b=HU.born(w,me.x+Math.sin(y)*1.3,me.z-Math.cos(y)*1.3,y+Math.PI); b.age=3; HU.grab(b); log('caught',w); let was=''; setInterval(()=>{ const n=a.card.on?'page':document.getElementById('floor').textContent||''; if(n!==was){ was=n; log('seen',n); } },30); }""",who)
        t=time.time(); done=False
        while time.time()-t<70:
            L=await J("window.__L"); 
            if tap and not done and any(k[1]=='clarinet' for k in L): await asyncio.sleep(tap); await pg.touchscreen.tap(150,80); done=True
            if any(k[1]=='his game begins' for k in L): break
            await asyncio.sleep(.1)
        for k in await J("window.__L"): print('  ',k)
        print('problems',bad[:6]); await b.close()
asyncio.run(main())
