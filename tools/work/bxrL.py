# the counting boxer in the maze: bxr.py out.jpg C "n:code;;n:code…"  (b = he, g, app, me, HU in reach)
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
INIT="""async o=>{ const g=window.__game,app=g.app,HU=app.HU,G=app.G,me=g.me; if(!app.came){ await app.beings(); app.came=true; } app.RUN.ring=true; await app.hidden(); if(app.fists.load()) app.kit.ready(app.P.scrap); HU.quiet=true; HU.view?.(false); for(const b of [...HU.list]) HU.gone(b,'x'); G.hold=false; G.dark=false; g.set({x:o.x??6.0,z:o.z??5.2,yaw:o.yaw??1.2,ty:o.yaw??1.2,pitch:-.03,tp:-.03,vx:0,vz:0}); g.fix=1; if(!window.__lit){ await g.relight(); window.__lit=1; } g.turnTorch(!!o.torch); app.RUN.mitt=null; const tick=window.__tick=()=>{ const dt=1/60*(app.slow||1); if(!G.hold) g.walk(dt); G.step(dt); app.hands?.step(dt); g.settle(1/60); }; for(let i=0;i<20;i++) tick(); const d=o.d||4,a=(o.yaw??1.2)+(o.side||0),x=me.x+Math.sin(a)*d,z=me.z-Math.cos(a)*d; const b=window.__b=HU.born('boxer',x,z,o.back?a:Math.atan2(me.x-x,-(me.z-z))); return [BO=!!g.BO.boxer,g.BO.F.boxer?.bones.length,app.gl.getError()]; }"""
STEP="""([n,code])=>{ const g=window.__game,app=g.app,G=app.G,HU=app.HU,me=g.me,b=window.__b; const err=[]; try{ for(let i=0;i<n;i++) window.__tick(); if(code) eval(code); }catch(e){ err.push(String(e.stack).slice(0,300)); } g.fix=1; window.__acc=4; const r=g.draw(G.t); return [+G.t.toFixed(2),r.err,b.mode,+(b.c||0).toFixed(1),+Math.hypot(b.x-me.x,b.z-me.z).toFixed(2),+(b.v||0).toFixed(1),!!HU.scene,HU.list.length,app.gl.getError(),...err]; }"""
async def main():
    o=eval(sys.argv[4]) if len(sys.argv)>4 else {}; L=[x.split(':',1) for x in sys.argv[3].split(';;')]; C=int(sys.argv[2]); V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); print(await pg.evaluate(INIT,o))
        for n,c in L: print(await pg.evaluate(STEP,[int(n),c])); a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=90),np.uint8),1); V.append(cv2.resize(a,(1280,720),interpolation=cv2.INTER_AREA))
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,86])
asyncio.run(main())
