import asyncio,subprocess,os,cv2,numpy as np,sys
from playwright.async_api import async_playwright
exec(open('/home/claude/work/dl.py').read().split('async def main')[0])
async def main():
    V=[]; js=open('/home/claude/deal/ears.js').read()
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:400])); pg.on('console',lambda m:print('[c]',m.text[:400]) if m.type in('error','warning') else None)
        for plain,near,u,v,f in eval(sys.argv[2]):
            await pg.evaluate("([p,n,u,v,f])=>{ window.__silent=true; window.__met=true; window.__plain=p; window.__near=n; window.__u=u; window.__v=v; window.__f=f; window.__auto=null; }",[plain,near,u,v,f]); r=await pg.evaluate(INIT,js); s=await pg.evaluate(STEP,[1.2,DT,'']); e=await pg.evaluate(SEEN); print(plain,near,r,s[-1] if len(s)>5 else '',e if e[0] or e[1] else '')
            a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='png'),np.uint8),1); V.append(cv2.resize(a,(640,360),interpolation=cv2.INTER_AREA))
    C=int(sys.argv[3]); 
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,90])
asyncio.run(main())
