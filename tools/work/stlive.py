# the whole way in real time: caught by the tall one, his game, won or lost, back in the maze. stlive.py win|lose
import asyncio,sys,time
from playwright.async_api import async_playwright
async def main():
    win=sys.argv[1]=='win'
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300]))
        for _ in range(60):
            if await pg.evaluate("()=>{ const a=window.__game?.app; return !!(a?.came&&!a.G.hold&&a.BO.dressed); }"): break
            await asyncio.sleep(1)
        print(await pg.evaluate("()=>{ const g=window.__game,app=g.app,HU=app.HU,me=g.me; HU.quiet=true; for(const b of [...HU.list]) HU.gone(b,'x'); const b=HU.born('long',me.x+Math.sin(me.yaw)*1.2,me.z-Math.cos(me.yaw)*1.2,me.yaw+Math.PI); b.mode='hunt'; HU.grab(b); return [me.x.toFixed(2),me.z.toFixed(2),app.RUN.ring]; }")); t0=time.time(); last=None; did=False
        while time.time()-t0<170:
            s=await pg.evaluate("()=>{ const g=window.__game,app=g.app,U=app.statues,me=g.me; return [U.on?U.m:'-',document.getElementById('floor').className,app.G.hold,!!app.G.dark,me.x.toFixed(1)+' '+me.z.toFixed(1),JSON.stringify(app.RUN.gone||{}),document.getElementById('say').textContent.slice(0,40),app.HU.list.length]; }")
            if s!=last: print(round(time.time()-t0,1),s); last=s
            if s[0]=='line' and not did: did=True; await pg.evaluate("w=>{ const U=window.__game.app.statues,me=window.__game.me,A=U.A; if(w){ me.x=U.f.x+A.dx*1.2; me.z=U.f.z+A.dz*1.2; } else { U.strikes=2; window.__game.app.keys.KeyW=true; } }",win)
            if did and s[0]=='-' and not s[2]:
                print('back')
                for i in range(14): print(round(time.time()-t0,1),await pg.evaluate("()=>{ const a=window.__game.app; return [a.gorgon.seen,a.RUN.head,document.getElementById('say').textContent.slice(0,30)]; }")); await (pg.screenshot(path='/tmp/won.png') if i==5 else asyncio.sleep(.7))
                break
            await asyncio.sleep(.6)
asyncio.run(main())
