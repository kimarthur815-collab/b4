# red light, green light: he hears you run and gabbles the rest, in yellow. quick.py out.jpg [W H]
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
INIT=open('/home/claude/work/st.py').read().split('INIT="""')[1].split('"""')[0]
STEP="""([n,run,till,syl])=>{ const g=window.__game,app=g.app,U=app.statues,K=app.keys; let i=0; for(;i<n;i++){ if(!U.on) break; K.KeyW=U.m==='line'&&U.n<9; K.ShiftLeft=run&&U.m==='line'; g.walk(1/60); U.step(1/60); app.hands?.step(1/60); g.settle(1/60); if(till&&U.m===till&&(!syl||U.n>=syl)) break; } g.fix=1; window.__acc=4; const r=g.draw(app.G.t); const e=document.getElementById('flower'); return [i,+U.T.toFixed(2),U.m,U.n,U.quick,r.err,e.className,e.textContent,document.getElementById('say').textContent]; }"""
async def main():
    V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); print(await pg.evaluate(INIT,{}))
        for q in [[900,False,'line',2],[60,False,'line',4],[25,True,'line',4],[30,True,'line',7],[60,True,'line',10],[60,False,'look',0],[26,False,'',0]]: print(await pg.evaluate(STEP,q)); await asyncio.sleep(.25); V.append(cv2.resize(cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=92),np.uint8),1),(960,540),interpolation=cv2.INTER_AREA))
    V+=[np.zeros_like(V[0])]*(-len(V)%3); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+3]) for i in range(0,len(V),3)]),[1,88])
asyncio.run(main())
