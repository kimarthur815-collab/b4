# takes the pictures of the real place and the real one: shoot.py still|attack [seed]
import asyncio,sys,time,cv2,numpy as np
from playwright.async_api import async_playwright
JS=open('/home/claude/vn/real.js').read()
async def main():
    what=sys.argv[1]; seed=int(sys.argv[2]) if len(sys.argv)>2 else 3
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:600])); t=time.time()
        async def shot(f): await pg.screenshot(path='/home/claude/vn/out/'+f,timeout=120000); print(f,round(time.time()-t,1),flush=True)
        print(await pg.evaluate(JS,{'seed':seed}))
        if what=='still':
            await pg.evaluate("()=>{ window.__acc=6; R.draw(10); }"); await shot('car.png'); await pg.evaluate("()=>{ R.put(); R.draw(12); }"); await shot('ghost.png')
        else:
            await pg.evaluate("()=>{ window.__acc=3; R.put(1.05,.03); }"); print(await pg.evaluate("()=>R.grab()"))
            for i,to in enumerate((.10,.16,.21,.26,.32,.40,.50,.62,.78,.96)):
                r=await pg.evaluate("to=>{ const r=R.step(to), g=window.__game; for(let i=0;i<3;i++) g.draw(g.app.G.t); return r; }",to); print(r); await shot(f'att{i}.png')
asyncio.run(main())
