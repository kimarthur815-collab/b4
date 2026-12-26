# the same picture with other settings of the print: ev.py out.jpg place "guard long" "0,0,1,0 .16,.6,1.6,0 ..."
import asyncio,os,sys,cv2,numpy as np
from playwright.async_api import async_playwright
src=open('/home/claude/work/dl.py').read().split('async def main')[0]; exec(src)
MOVE=[l for l in open('/home/claude/work/pb.py').read().split('\n') if l.startswith('MOVE=')][0][8:-3]
async def main():
    out,ks,who,evs=sys.argv[1],[int(v) for v in sys.argv[2].split(',')],sys.argv[3].split(),sys.argv[4].split(); V=[]; fight=open('/home/claude/deal/fight.js').read()
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:400])); pg.on('console',lambda m:print('[c]',m.text[:300]) if m.type in('error','warning') else None)
        await pg.evaluate("([a,b,c])=>{ window.__silent=true; window.__met=true; window.__A=b; window.__B=c; window.__auto=null; }",[1,*who])
        for k in ks:
            await pg.evaluate(MOVE,k); r=await pg.evaluate(INIT,'app.pixel=248;'+fight+';U.px.shut=0;'); await pg.evaluate(STEP,[1.0,DT,''])
            for ev in evs:
                await pg.evaluate("v=>{ window.__game.app.deal.px.ev=v; }",[float(x) for x in ev.split(',')]); e=await pg.evaluate(SEEN); a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=93),np.uint8),1); h,w=a.shape[:2]; print(k,ev,'mean %.1f'%a[int(h*.12):int(h*.72)].mean(),e if e[0] or e[1] else ''); cv2.putText(a,ev,(8,h-10),0,.6,(80,220,255),2); V.append(cv2.resize(a,(BIG,round(BIG*h/w)),interpolation=cv2.INTER_AREA))
    C=len(evs); cv2.imwrite(out,np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,88])
asyncio.run(main())
