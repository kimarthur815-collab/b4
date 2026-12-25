# the whole way in real time: caught by the champion, three falls with the three pieces of film, his farewell, back in the maze with the gloves. boxlive.py out.jpg [skip]
import asyncio,sys,time,cv2,numpy as np
from playwright.async_api import async_playwright
BOT="""()=>{ const g=window.__game,app=g.app,Q=app.box,me=app.me,keys=app.keys; let i=0,s=0; const st=Q.step; Q.step=dt=>{ const n=Q.mode==='film'?1:5; for(let k=0;k<n&&Q.on;k++){ if(Q.mode==='fight'){ const b=Q.foe,d=Math.hypot(b.x-me.x,b.z-me.z); b.hp=Math.min(b.hp,9); Q.P.hp=Math.max(Q.P.hp,40); keys.KeyW=d>1.45; if(i%9===0) Q.press(s%2?'l':'r'); if(i%9===2){ Q.release(s%2?'l':'r'); s++; } i++; } else keys.KeyW=false; st(dt); } }; }"""
async def main():
    skip=len(sys.argv)>2 and sys.argv[2]=='skip'; V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300],flush=True)); pg.on('console',lambda m:print('[c]',m.text[:200],flush=True) if m.type in('error','warning') and '404' not in m.text else None)
        async def shot(): V.append(cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=90),np.uint8),1))
        for _ in range(90):
            if await pg.evaluate("()=>{ const a=window.__game?.app; return !!(a?.came&&!a.G.hold&&a.BO.dressed); }"): break
            await asyncio.sleep(1)
        await pg.evaluate("async()=>{ const a=window.__game.app; a.RUN.ring=true; await a.hidden(); await a.box.load(); }"); await pg.evaluate(BOT)
        print(await pg.evaluate("()=>{ const g=window.__game,app=g.app,HU=app.HU,me=g.me; app.G.won={}; HU.quiet=true; for(const b of [...HU.list]) HU.gone(b,'x'); const b=HU.born('boxer',me.x+Math.sin(me.yaw)*1.2,me.z-Math.cos(me.yaw)*1.2,me.yaw+Math.PI); HU.grab(b); return [me.x.toFixed(2),me.z.toFixed(2),app.RUN.ring]; }"),flush=True); t0=time.time(); last=None; seen=False; back=0; film=0
        while time.time()-t0<300:
            s=await pg.evaluate("()=>{ const g=window.__game,app=g.app,U=app.box,me=g.me; return [U.on?U.mode:'-',U.foe?.fell||0,U.foe?.n||0,document.getElementById('floor').className,app.G.hold,!!app.G.dark,app.film.on,me.x.toFixed(1)+' '+me.z.toFixed(1),JSON.stringify(app.RUN.gone||{}),JSON.stringify(app.RUN.mitt),document.getElementById('say').textContent.slice(0,40),document.body.className]; }")
            k=s if not s[0] in('fight',) else s[:2]
            if k!=last: print(round(time.time()-t0,1),s,flush=True)
            if s[6] and (last is None or not last[6:7]==[True]): film=time.time()
            if film and s[6] and time.time()-film>(1.8 if skip else 4) : await shot(); film=0; (await pg.mouse.click(400,300)) if skip else None
            if s[0]=='give' and (last or ['?'])[0]!='give': await asyncio.sleep(1.5); await shot()
            last=k
            if s[0]!='-': seen=True
            if seen and s[0]=='-' and not s[4]:
                back+=1
                if back>8: break
            await asyncio.sleep(.35)
        await shot()
    W=960; V=[cv2.resize(v,(W,round(W*v.shape[0]/v.shape[1])),interpolation=cv2.INTER_AREA) for v in V]; V+=[np.zeros_like(V[0])]*(-len(V)%3); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+3]) for i in range(0,len(V),3)]),[1,86])
asyncio.run(main())
