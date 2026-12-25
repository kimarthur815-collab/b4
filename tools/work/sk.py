# the search for the little one, by hand: sk.py out.jpg C "n:code;;…" [W]
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
INIT="""async o=>{ const g=window.__game,app=g.app,HU=app.HU,G=app.G,me=g.me; if(!app.came){ await app.beings(); app.came=true; } app.RUN.ring=true; await app.hidden(); HU.quiet=true; for(const b of [...HU.list]) HU.gone(b,'x'); if(o.lv){ app.RUN.lv=o.lv; app.M.setSeed(app.RUN.seed,o.lv); app.fresh(); G.enter(false); await app.light(); } g.set({x:o.x??6.0,z:o.z??5.2,yaw:1.2,ty:1.2,pitch:-.03,tp:-.03,vx:0,vz:0}); g.fix=1; await g.relight(); const Q=app.seek; if(Q.on) Q.end(); window.__res='-'; Q.bout('guard',()=>{}).then(v=>window.__res=v); for(let i=0;i<200&&!Q.on;i++) await new Promise(r=>setTimeout(r,50)); window.__tick=(n=1)=>{ for(let i=0;i<n;i++){ if(!Q.on) return i; g.walk(1/60); Q.step(1/60); app.hands?.step(1/60); g.settle(1/60); } return n; }; window.__to=(d=2.4,s=.55)=>{ /* stand before her and look at her */ const h=Q.g, F=HU.player(), N=HU.net; let b=null; for(let k=0;k<48;k++){ const a=k/48*6.283,x=h.x+Math.sin(a)*d,z=h.z-Math.cos(a)*d; if(!N.free(F,x,z)||!app.M.sees([x,1.55,z],[h.x,s,h.z],9)) continue; const q=Math.abs(Math.atan2(Math.sin(a-h.yaw),Math.cos(a-h.yaw))); if(!b||q<b[0]) b=[q,x,z]; } if(!b) return 'no'; const y=Math.atan2(h.x-b[1],-(h.z-b[2])); g.set({x:b[1],z:b[2],yaw:y,ty:y,pitch:Math.atan2(s-1.55,d),tp:Math.atan2(s-1.55,d),vx:0,vz:0}); return b.map(v=>+v.toFixed(1)); }; return [Q.ready,Q.on,Q.spots,Q.log,app.gl.getError()]; }"""
STEP="""async ([n,code])=>{ const g=window.__game,app=g.app,G=app.G,me=g.me,Q=app.seek; const err=[]; let k=0,ex; try{ k=window.__tick(n); if(code) ex=await eval('(async()=>{'+code+'})()'); }catch(e){ err.push(String(e.stack).slice(0,400)); } g.fix=1; window.__acc=4; const r=G.dark?{err:0}:g.draw(G.t); return [k,Q.m,Q.n,'left '+Math.round(Q.left||0),Q.g?'her '+Math.hypot(Q.g.x-me.x,Q.g.z-me.z).toFixed(1):'-','low '+(Q.low||0).toFixed(1),window.__res,document.getElementById('say').textContent.slice(0,34),r.err,ex,...err]; }"""
async def main():
    o=eval(sys.argv[5]) if len(sys.argv)>5 else {}; L=[x.split(':',1) for x in sys.argv[3].split(';;')]; C=int(sys.argv[2]); V=[]; W=int(sys.argv[4]) if len(sys.argv)>4 else 480
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); pg.on('console',lambda m:print('[c]',m.text[:300]) if m.type in('error','warning') and '404' not in m.text else None); print(await pg.evaluate(INIT,o))
        for n,c in L:
            shot=not n.startswith('-'); print(await pg.evaluate(STEP,[abs(int(n)),c]))
            if shot: a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=92),np.uint8),1); V.append(cv2.resize(a,(W,round(W*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA))
        print(await pg.evaluate("()=>window.__game.app.seek.log"))
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,88])
asyncio.run(main())
