# the whole way in real time: caught by the crawler, three rounds with a bot at the keys, the pieces of film, the end, back in the maze with the hammers. btlive.py [miss]
import asyncio,sys,time
from playwright.async_api import async_playwright
BOT="""miss=>{ const g=window.__game,Q=g.app.beat,K=['ArrowLeft','ArrowDown','ArrowUp','ArrowRight']; const f=()=>{ requestAnimationFrame(f); if(!Q.on||Q.m!=='play') return; for(const q of Q.song.N) if(!q.s&&!q.x&&Q.v>=q.t-.02){ q.x=1; if(Math.random()>=miss) dispatchEvent(new KeyboardEvent('keydown',{code:K[q.d],key:K[q.d],bubbles:true,cancelable:true})); } }; f(); /* this machine draws five pictures a second: the game itself takes several steps for each */ const st=Q.step; Q.step=dt=>{ const n=Q.m==='film'?1:6; for(let i=0;i<n&&Q.on;i++){ st(dt); if(Q.m==='play') for(const q of Q.song.N) if(!q.s&&!q.x&&Q.v>=q.t-.02){ q.x=1; if(Math.random()>=miss) dispatchEvent(new KeyboardEvent('keydown',{code:K[q.d],key:K[q.d],bubbles:true,cancelable:true})); } } }; }"""
async def main():
    miss=float(sys.argv[1]) if len(sys.argv)>1 else 0
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300],flush=True)); pg.on('console',lambda m:print('[c]',m.text[:200],flush=True) if m.type in('error','warning') and '404' not in m.text else None)
        for _ in range(90):
            if await pg.evaluate("()=>{ const a=window.__game?.app; return !!(a?.came&&!a.G.hold&&a.BO.dressed&&a.beat?.ready); }"): break
            await asyncio.sleep(1)
        await pg.evaluate(BOT,miss)
        print(await pg.evaluate("()=>{ const g=window.__game,app=g.app,HU=app.HU,me=g.me; HU.quiet=true; for(const b of [...HU.list]) HU.gone(b,'x'); const b=HU.born('crawler',me.x+Math.sin(me.yaw)*1.2,me.z-Math.cos(me.yaw)*1.2,me.yaw+Math.PI); HU.grab(b); return [me.x.toFixed(2),me.z.toFixed(2),app.RUN.ring]; }"),flush=True); t0=time.time(); last=None; seen=False; back=0
        while time.time()-t0<330:
            s=await pg.evaluate("()=>{ const g=window.__game,app=g.app,U=app.beat,me=g.me; return [U.on?U.m:'-',U.r,U.hits,U.miss,document.getElementById('floor').className,app.G.hold,!!app.G.dark,app.film.on,me.x.toFixed(1)+' '+me.z.toFixed(1),JSON.stringify(app.RUN.gone||{}),JSON.stringify(app.RUN.tool),document.getElementById('say').textContent.slice(0,40),document.body.className]; }")
            k=[v for i,v in enumerate(s) if i not in(2,3)]
            if k!=last: print(round(time.time()-t0,1),s,flush=True); last=k
            if s[0]!='-': seen=True
            if s[0]=='-' and not s[5] and seen:
                back+=1
                if back>9: print('back',flush=True); break
            await asyncio.sleep(.7)
        print(await pg.evaluate("()=>window.__game.app.beat.log"),flush=True)
asyncio.run(main())
