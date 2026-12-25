# red light, green light with the tall one: st.py out.jpg C win|lose  — a bot walks while he talks
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
INIT="""async o=>{ const g=window.__game,app=g.app,HU=app.HU,G=app.G,me=g.me; if(!app.came){ await app.beings(); app.came=true; } app.RUN.ring=true; HU.quiet=true; for(const b of [...HU.list]) HU.gone(b,'x'); G.hold=true; G.dark=false; if(o.x!==undefined) g.set({x:o.x,z:o.z}); g.fix=1; window.__res='-'; app.statues.end(); app.statues.bout('long',()=>{}).then(v=>window.__res=v); for(let i=0;i<400&&!app.statues.on;i++) await new Promise(r=>setTimeout(r,50)); const A=app.statues.A; return [app.statues.on,A&&{L:+A.L.toFixed(1),c:[A.cx,A.cz],d:[A.dx,A.dz],s:+A.s.toFixed(1)},app.statues.log]; }"""
STEP="""([n,mode,till])=>{ const g=window.__game,app=g.app,U=app.statues,me=g.me,K=app.keys; const err=[],o_={s:1}; let i=0; try{ for(;i<n;i++){ if(!U.on) break; const go=U.m==='line'&&U.n<(mode==='win'?7:99)||mode==='lose'&&U.m==='look'; K.KeyW=go; g.walk(1/60); U.step(1/60); app.hands?.step(1/60); g.settle(1/60); if(till&&U.m===till) break; } }catch(e){ err.push(String(e.stack).slice(0,400)); } g.fix=1; if(o_.s&&U.m==='line') U.strikes=2; window.__acc=4; const r=g.draw(app.G.t); return [i,+U.T.toFixed(1),U.m,U.n,U.strikes,U.f?+Math.hypot(U.f.x-me.x,U.f.z-me.z).toFixed(2):null,window.__res,r.err,document.getElementById('flower')?.textContent,...err]; }"""
async def main():
    mode=sys.argv[3]; C=int(sys.argv[2]); L=eval(sys.argv[4]); o=eval(sys.argv[5]) if len(sys.argv)>5 else {}; V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); print(await pg.evaluate(INIT,o))
        for q in L:
            n,till,shot=(list(q)+[1])[:3] if len(q)<3 else q; print(await pg.evaluate(STEP,[n,mode,till]))
            if shot: a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=90),np.uint8),1); V.append(cv2.resize(a,(480,270),interpolation=cv2.INTER_AREA))
        print(await pg.evaluate("()=>{ const U=window.__game.app.statues; return [window.__res,U.log.slice(-14)]; }"))
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,87])
asyncio.run(main())
