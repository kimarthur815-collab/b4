import asyncio,sys,cv2,numpy as np,json
from playwright.async_api import async_playwright
STEP=open('gl2.py').read().split('STEP="""')[1].split('"""')[0]
async def main():
    M=json.loads(sys.argv[1]); L=[x.split(':',1) for x in sys.argv[2].split(';;')]; C=int(sys.argv[4]); V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]
        await pg.evaluate("m=>{ window.__m=m; }",M); await pg.evaluate(open('mz.js').read())
        for n,c in L:
            r=await pg.evaluate(STEP,[int(n),c]); print(r['t'],'on' if r['on'] else '--','torch' if r['torch'] else 'dark',r['left'],r['jolt_mm'],r['who'],r['err']); a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=90),np.uint8),1); V.append(cv2.resize(a,(480,270),interpolation=cv2.INTER_AREA))
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[3],np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,86])
asyncio.run(main())
