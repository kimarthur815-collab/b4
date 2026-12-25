# after.py out.jpg who W "mode:T,mode:T,..." : pictures of what comes after the knock-out
import asyncio,sys,json,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    out,who,W,L=sys.argv[1],sys.argv[2],int(sys.argv[3]),[a.split(':') for a in sys.argv[4].split(',')]; V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=None
        for c in b.contexts:
            for q in c.pages:
                if '8101' in q.url: pg=q
        await pg.evaluate("w=>{ window.__a={who:w}; }",who); print(await pg.evaluate(open('lose.js').read()))
        for m,T in L:
            r=await pg.evaluate("([m,T])=>{ const g=window.__game,X=g.app.box; let n=0; if(m==='now'){ for(let i=0;i<T*60;i++) X.step(1/60); } else while(!(X.mode===m&&X.T>=T)&&n++<2400) X.step(1/60); g.fix=1; window.__acc=6; for(let i=0;i<1;i++) g.draw(X.t); return [X.mode,+X.T.toFixed(2),n,X.foe?+Math.hypot(X.foe.x-g.me.x,X.foe.z-g.me.z).toFixed(2):0]; }",[m,float(T)]); print(r); im=await pg.screenshot(type='jpeg',quality=92); a=cv2.imdecode(np.frombuffer(im,np.uint8),1); V.append(cv2.resize(a,(W,round(W*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA))
    C=3; 
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite(out,np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,88])
asyncio.run(main())
