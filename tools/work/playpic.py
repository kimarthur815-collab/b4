import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    JS=open('/home/claude/work/live/play.js').read(); V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300]))
        for o in ({'k':'beat','who':'crawler','sec':9,'lv':0},{'k':'seek','who':'guard','sec':14,'lv':0},{'k':'statues','who':'long','sec':12,'lv':1}):
            r=await pg.evaluate(JS,o); q=cv2.imdecode(np.frombuffer(await pg.screenshot(type='png'),np.uint8),1); print(o['k'],r,round(float(q.mean()),1),flush=True); V.append(cv2.resize(q,(800,450),interpolation=cv2.INTER_AREA)); await pg.evaluate("k=>{ try{ window.__game.app[k].end(); }catch(e){} window.__game.G.hold=false; }",o['k'])
    cv2.imwrite(sys.argv[1],np.hstack(V),[1,88])
asyncio.run(main())
