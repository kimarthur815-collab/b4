# the hammer thrown at somebody, seen with my own eyes: hx.py out.jpg who dist "times"
import asyncio,os,sys,cv2,numpy as np
from playwright.async_api import async_playwright
src=open('/home/claude/work/cl.py').read(); INIT=src.split('INIT="""')[1].split('"""')[0]
STEP="""async (to)=>{ const g=window.__game,app=g.app,G=app.G,HU=app.HU,e=[]; while(window.__tt<to-1e-6){ window.__tt+=1/60; if(!window.__used&&window.__tt>.25){ window.__used=1; app.RUN.cloth=null; app.RUN.tool={n:3}; app.hammer.load(); const ok=app.hammer.use(); e.push('throw '+ok); if(!ok) e.push(JSON.stringify({has:app.hammer.has(),box:!!app.box?.on,hold:!!G.hold,read:!!G.read,dark:!!G.dark,hide:!!app.hide?.on,mov:!!app.hide?.moving?.(),ride:!!app.lift?.ride,sc:!!HU.scene,st:app.stuck,up:app.hands?.up,dr:!!app.drawing?.(),pl:!!app.playing?.()})); } if(!G.hold) g.walk(1/60); G.step(1/60); app.hands?.step(1/60); g.settle(1/60); g.look(); if(HU.scene){ e.push('CAUGHT'); break; } } const b=window.__b; return [window.__tt.toFixed(2),b.mode,b.out?'OUT '+b.out.t.toFixed(2):'','d '+Math.hypot(b.x-g.me.x,b.z-g.me.z).toFixed(1),document.getElementById('say').textContent.slice(0,40),...e]; }"""
SEEN="""()=>{ const g=window.__game; g.fix=1; window.__acc=6; g.look(); const r=g.draw(g.app.G.t); return [r.err,g.app.gl.getError()]; }"""
async def main():
    V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); await pg.evaluate("()=>{ window.__used=0; }"); print(await pg.evaluate(INIT,[sys.argv[2],'',float(sys.argv[3])]))
        for t in sys.argv[4].split(','):
            r=await pg.evaluate(STEP,float(t)); print(r,await pg.evaluate(SEEN)); q=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=95),np.uint8),1)
            if os.environ.get('RAW'): os.makedirs(os.environ['RAW'],exist_ok=True); cv2.imwrite(f"{os.environ['RAW']}/{len(V):02d}.png",q)
            q=cv2.resize(q,(640,round(640*q.shape[0]/q.shape[1])),interpolation=cv2.INTER_AREA); q=np.clip(255*np.power(q/255.0,.75),0,255).astype(np.uint8); cv2.putText(q,t,(8,18),0,.5,(90,255,140),1,cv2.LINE_AA); V.append(q)
    while len(V)%3: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+3]) for i in range(0,len(V),3)]),[1,88])
asyncio.run(main())
