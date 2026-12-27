# the same places of every floor, to compare how bright they are: spotpic.py outdir [n] [torch] ; prints how bright the pictures are
import asyncio,sys,os,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    D=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 4; tor=len(sys.argv)>3 and sys.argv[3]=='1'; os.makedirs(D,exist_ok=True); JS=open('/home/claude/work/live/spots.js').read(); A=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); await pg.add_style_tag(content='#stage > *:not(canvas), #stage ~ *{visibility:hidden!important}')
        for lv in range(4):
            for k in range(n):
                r=await pg.evaluate(JS,{'lv':lv,'n':k,'torch':tor}); q=cv2.imdecode(np.frombuffer(await pg.screenshot(type='png'),np.uint8),1); cv2.imwrite(f'{D}/{lv}{k}.png',q); y=q.astype(np.float32).mean(2); v=[round(float(y.mean()),1),*[round(float(np.percentile(y,z))) for z in (10,50,90,98)]]; A.append(v); print(lv,k,r,'mean, 10%, 50%, 90%, 98%:',v,flush=True)
    A=np.array(A); print('all',A.mean(0).round(1).tolist()); R=[]
    for lv in range(4): R.append(np.hstack([cv2.resize(cv2.imread(f'{D}/{lv}{k}.png'),(560,315),interpolation=cv2.INTER_AREA) for k in range(n)]))
    cv2.imwrite(f'{D}/all.jpg',np.vstack(R),[1,88])
asyncio.run(main())
