# her, standing off in the car park: stand.py D off yaw_look out.png [pose t] ...
import asyncio,sys,time
from playwright.async_api import async_playwright
JS=open('/home/claude/vn/real.js').read()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:600])); t=time.time()
        if not await pg.evaluate("()=>!!window.R"): print(await pg.evaluate(JS,{'seed':3}),round(time.time()-t,1),flush=True)
        for a in sys.argv[1:]:
            D,off,T,f,L=(a+",0.16").split(",")[:5] if a.count(",")<4 else a.split(","); await pg.evaluate("([D,off,T,L])=>{ const g=window.__game,HU=g.HU; if(R.b) HU.gone(R.b,'x'); R.b=null; window.__acc=4; R.put(D,off); const b=R.b.f; b.pose('stand',T); b.fk(); b.look([g.cam.x,g.cam.y,g.cam.z],1,1.6,.16); b.jaw(-.02); b.send(); R.draw(5,L||.16); }",[float(D),float(off),float(T),float(L)]); await pg.screenshot(path='/home/claude/vn/out/'+f,timeout=120000); print(f,round(time.time()-t,1),flush=True)
asyncio.run(main())
