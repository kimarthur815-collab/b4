# mz.py out.jpg W C "n:code;n:code;…" : n ticks, then the code, then a picture
import asyncio,sys,json,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    out,W,C,L=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4].split(';;'); V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=None
        for c in b.contexts:
            for q in c.pages:
                if '810' in q.url: pg=q
        print(await pg.evaluate(open('mz.js').read()))
        for l in L:
            n,_,code=l.partition(':')
            r=await pg.evaluate("([n,code])=>{ const g=window.__game,app=g.app,G=app.G,HU=app.HU,F=app.fists,X=app.box,me=g.me,b=window.__b; for(let i=0;i<n;i++) window.__tick(); if(code) eval(code); g.fix=1; window.__acc=window.__still_acc||4; const r=g.draw(G.t); return [+G.t.toFixed(2),r.err,app.slow&&+app.slow.toFixed(2),F.left(),HU.list.map(b=>[b.who,b.mode,+Math.hypot(b.x-me.x,b.z-me.z).toFixed(2)]).join('|'),!!HU.scene]; }",[int(n),code]); print(r); im=await pg.screenshot(type='jpeg',quality=92); a=cv2.imdecode(np.frombuffer(im,np.uint8),1); V.append(cv2.resize(a,(W,round(W*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA))
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite(out,np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,88])
asyncio.run(main())
