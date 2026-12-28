# storyflow.py [skip] : she and the gambler tell theirs only after their games. both games are won at once here: what comes after that, in real time in the page that reopen.sh has open
import asyncio,sys,time
from playwright.async_api import async_playwright
async def main():
    skip='skip' in sys.argv
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300],flush=True)); pg.on('console',lambda m:print('[c]',m.text[:200],flush=True) if m.type in('error','warning') and '404' not in m.text else None)
        for who,k in (('woman','novel'),('cover','deal')):
            print(who,await pg.evaluate("""async([who,k])=>{ const g=window.__game,app=g.app,G=app.G,HU=app.HU; if(!app[k]||!app.BO.C||!app.BO.dressed) await g.later(); app.came=true; app.RUN.ring=true; HU.quiet=true; for(const b of [...HU.list]) HU.gone(b,'x'); const X=app[k]; X.ready=true; const was=X.bout; X.bout=async(w,ready)=>{ await new Promise(r=>setTimeout(r,500)); ready?.(); await new Promise(r=>setTimeout(r,700)); return true; }; window.__done=0; G.hold=true; G.bout(who,()=>{}).then(()=>{ window.__done=1; X.bout=was; }); return [G.plays(who)===X,G.tale(who)]; }""",[who,k]),flush=True); t0=time.time(); last=None; saw=0
            while time.time()-t0<120:
                s=await pg.evaluate("()=>{ const g=window.__game,app=g.app; return [app.past.on,app.past.last,document.getElementById('floor').className,app.G.hold,!!app.G.dark,JSON.stringify(app.RUN.tool||null),document.getElementById('say').textContent.slice(0,40),document.querySelector('#past .say')?.textContent.slice(0,18),window.__done,document.getElementById('past')?.className]; }")
                if s!=last: print(round(time.time()-t0,1),s,flush=True); last=s
                if s[0] and not saw: saw=time.time()
                if skip and saw and time.time()-saw>2.5:
                    for _ in (0,1): await pg.evaluate("()=>dispatchEvent(new KeyboardEvent('keydown',{code:'Space',key:' ',bubbles:true,cancelable:true}))"); await asyncio.sleep(.5)
                if s[8] and not s[3] and time.time()-t0>8: break
                await asyncio.sleep(.35)
            await asyncio.sleep(2.5); print('after',await pg.evaluate("()=>{ const g=window.__game,app=g.app; return [app.G.hold,!!app.G.dark,JSON.stringify(app.RUN.tool||null),localStorage.getItem('b4-heard'),app.G.tale('woman'),app.G.tale('cover')]; }"),flush=True)
asyncio.run(main())
