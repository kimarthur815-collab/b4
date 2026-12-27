# close to things, where they really are: nearpic.py outdir name:k=..,d=..,a=.. ...
import asyncio,sys,os,cv2,json,numpy as np
from playwright.async_api import async_playwright
async def main():
    D=sys.argv[1]; os.makedirs(D,exist_ok=True); JS=open('/home/claude/work/live/near.js').read()
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); await pg.add_style_tag(content='#stage > *:not(canvas), #stage ~ *{visibility:hidden!important}')
        for s in sys.argv[2:]:
            n,r=s.split(':'); o={}; 
            for q in r.split(','): k,v=q.split('='); o[k]=v if k=='k' else float(v)
            print(n,await pg.evaluate(JS,o),flush=True); q=cv2.imdecode(np.frombuffer(await pg.screenshot(type='png'),np.uint8),1); cv2.imwrite(f'{D}/{n}.png',q)
asyncio.run(main())
