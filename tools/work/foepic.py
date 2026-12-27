# those who live there, in the light and in the dark: foepic.py out.jpg
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    JS=open('/home/claude/work/live/foe.js').read(); V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); await pg.add_style_tag(content='#stage > *:not(canvas), #stage ~ *{visibility:hidden!important}')
        for who,lv in (('crawler',0),('woman',1),('guard',2),('boxer',2),('long',3)):
            R=[]
            for o in ({'dark':0},{'dark':1},{'dark':1,'torch':1}):
                r=await pg.evaluate(JS,{'who':who,'lv':lv,'d':6.5,**o}); q=cv2.imdecode(np.frombuffer(await pg.screenshot(type='png'),np.uint8),1); print(r,o,round(float(q.mean()),1),flush=True); h,w=q.shape[:2]; R.append(cv2.resize(q[h//6:h-h//6,w//6:w-w//6],(640,360),interpolation=cv2.INTER_AREA))
            V.append(np.hstack(R))
    cv2.imwrite(sys.argv[1],np.vstack(V),[1,88])
asyncio.run(main())
