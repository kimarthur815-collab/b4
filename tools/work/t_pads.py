# the arrows on the floor pressed with a finger: t_pads.py out.jpg : where each of them lies on the screen and what a touch there does. the page must be open with touch
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; cdp=await pg.context.new_cdp_session(pg)
        W,H=await pg.evaluate("[innerWidth,innerHeight]"); await pg.evaluate("()=>{ const Q=window.__game.app.beat; if(!window.__was){ window.__was=Q.press; Q.press=d=>{ window.__p.push(d); return window.__was(d); }; } window.__p=[]; }")
        print('size',W,H,await pg.evaluate("()=>{ const q=document.getElementById('pads'),r=q.getBoundingClientRect(),s=getComputedStyle(q); return [q.hidden,s.display,Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height),q.children.length]; }"))
        for y in (.55,.86):
            row=[]
            for i in range(0,21):
                x=min(W-2,max(1,W*i/20)); await pg.evaluate("window.__p=[]"); await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':H*y}]}); await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); r=await pg.evaluate("window.__p"); row.append(''.join('LDUR'[d] for d in r) or '.')
            print('height',y,' '.join(row))
        await pg.evaluate("window.__p=[]"); await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':W*.26,'y':H*.85,'id':1}]}); await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':W*.26,'y':H*.85,'id':1},{'x':W*.74,'y':H*.85,'id':2}]}); await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); print('two fingers',await pg.evaluate("window.__p"))
        await pg.evaluate("()=>{ const g=window.__game; window.__game.app.beat.press(1); window.__tick(1); g.fix=1; window.__acc=4; g.draw(g.app.G.t); }"); await pg.screenshot(path=sys.argv[1],type='jpeg',quality=92)
asyncio.run(main())
