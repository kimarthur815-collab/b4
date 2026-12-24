# the whole way in real time: caught by the guard, three times found, the pieces of film, the end, back in the maze with his torch
import asyncio,sys,time
from playwright.async_api import async_playwright
TO="""()=>{ const g=window.__game,app=g.app,Q=app.seek,h=Q.g,HU=app.HU,F=HU.player(),N=HU.net; let b=null; for(let k=0;k<48;k++){ const a=k/48*6.283,x=h.x+Math.sin(a)*2.4,z=h.z-Math.cos(a)*2.4; if(!N.free(F,x,z)||!app.M.sees([x,1.55,z],[h.x,.55,h.z],9)) continue; const q=Math.abs(Math.atan2(Math.sin(a-h.yaw),Math.cos(a-h.yaw))); if(!b||q<b[0]) b=[q,x,z]; } if(!b) return 'no'; const y=Math.atan2(h.x-b[1],-(h.z-b[2])); Object.assign(g.me,{x:b[1],z:b[2],yaw:y,ty:y,pitch:-.4,tp:-.4,vx:0,vz:0}); return 'there'; }"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300],flush=True)); pg.on('console',lambda m:print('[c]',m.text[:200],flush=True) if m.type in('error','warning') and '404' not in m.text else None)
        for _ in range(90):
            if await pg.evaluate("()=>{ const a=window.__game?.app; return !!(a?.came&&!a.G.hold&&a.BO.dressed&&a.seek?.ready); }"): break
            await asyncio.sleep(1)
        print(await pg.evaluate("()=>{ const g=window.__game,app=g.app,HU=app.HU,me=g.me; HU.quiet=true; for(const b of [...HU.list]) HU.gone(b,'x'); const b=HU.born('guard',me.x+Math.sin(me.yaw)*1.2,me.z-Math.cos(me.yaw)*1.2,me.yaw+Math.PI); b.mode='chase'; b.ba=[0,0]; HU.grab(b); return [me.x.toFixed(2),me.z.toFixed(2),app.RUN.ring]; }"),flush=True); t0=time.time(); last=None; did=set(); back=0
        while time.time()-t0<260:
            s=await pg.evaluate("()=>{ const g=window.__game,app=g.app,U=app.seek,me=g.me; return [U.on?U.m:'-',U.n,document.getElementById('floor').className,app.G.hold,!!app.G.dark,app.film.on,me.x.toFixed(1)+' '+me.z.toFixed(1),JSON.stringify(app.RUN.gone||{}),JSON.stringify(app.RUN.beam),document.getElementById('say').textContent.slice(0,40)]; }")
            if s!=last: print(round(time.time()-t0,1),s,flush=True); last=s
            if s[0]=='go' and s[1] not in did: did.add(s[1]); print(await pg.evaluate(TO),flush=True)
            if s[0]=='-' and not s[3] and did:
                back+=1
                if back>9: print('back',flush=True); break
            await asyncio.sleep(.7)
asyncio.run(main())
