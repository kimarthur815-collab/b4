import asyncio,sys,json,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    out,W,C,L=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),json.loads(sys.argv[4]); V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '8101' in q.url][0]
        for o in L:
            r=await pg.evaluate("o=>{ const g=window.__game; __put(o); if(o.js) eval(o.js); let r; g.fix=1; g.expo(o.expo||1); for(let k=0;k<3;k++) r=g.draw((o.t||3)+k*.001); return r; }",o); im=await pg.screenshot(type='jpeg',quality=92); a=cv2.imdecode(np.frombuffer(im,np.uint8),1); V.append(cv2.resize(a,(W,round(W*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA))
        print(r)
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite(out,np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,88])
asyncio.run(main())
