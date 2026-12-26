# the tall one before the last elevator: ld.py out.jpg "times after he was called" : nobody but him is left on B1, I stand in the open elevator
import asyncio,os,sys,cv2,numpy as np
from playwright.async_api import async_playwright
INIT="""async ()=>{ const g=window.__game,app=g.app,HU=app.HU,G=app.G,me=g.me; if(!app.came){ await app.beings(); app.came=true; } app.RUN.ring=true; await app.hidden(); if(!app.BO.C||!app.BO.dressed) await g.later?.(); app.RUN.gone={crawler:1,woman:1,cover:1,boxer:1,guard:1}; app.RUN.lv=3; g.M.setSeed(app.RUN.seed,3); app.marks.fresh(); app.fresh(); G.hold=false; G.enter(true); HU.mode='auto'; HU.none=false; HU.quiet=false; HU.next=G.t+999; G.view=null; const L=app.lift.at||app.lift.place(3,12); L.k=L.to=1; L.gone=false; L.plan=1; L.rushAt=999; const p=app.lift.world(L,-.1,-.9); g.set({x:p[0],z:p[1],vx:0,vz:0}); me.yaw=me.ty=Math.atan2(L.n,-L.c); me.pitch=me.tp=0; app.around(Math.floor(me.x/g.M.H),Math.floor(me.z/g.M.H)); await g.relight(); window.__z={t:0,L}; return [HU.cast(),app.lift.within()===L]; }"""
STEP="""async ([to,act])=>{ const g=window.__game,app=g.app,G=app.G,HU=app.HU,Z=window.__z,e=[]; if(act==='rush'){ const b=HU.rush(); e.push(b?b.who+' '+HU.way(b).toFixed(1):'nobody'); } if(act==='go') app.lift.go(); let n=0; while(Z.t<to&&n++<1200){ Z.t+=1/60; if(!G.hold) g.walk(1/60); G.step(1/60); app.hands?.step(1/60); g.settle(1/60); g.look(); } const R=app.lift.ride; return [Z.t.toFixed(2),R?R.m+' '+(R.b?.who||'')+' k'+Z.L.k.toFixed(2):'-',HU.list.map(b=>b.who+' '+b.mode+(b.gate?' gate':'')+' d'+Math.hypot(b.x-g.me.x,b.z-g.me.z).toFixed(1)).join(','),document.getElementById('say').textContent,HU.scene?'CAUGHT':'',...e]; }"""
SEEN="""()=>{ const g=window.__game; g.fix=1; window.__acc=6; g.look(); const r=g.draw(g.app.G.t); return [r.err,g.app.gl.getError()]; }"""
async def main():
    V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); print(await pg.evaluate(INIT))
        for s in sys.argv[2].split(','):
            t,_,a=s.partition(':'); r=await pg.evaluate(STEP,[float(t),a]); print(r,await pg.evaluate(SEEN)); os.environ.get('NOSAY') and await pg.evaluate("document.getElementById('say').className=''"); q=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=95),np.uint8),1); os.environ.get('RAW') and (os.makedirs(os.environ['RAW'],exist_ok=True),cv2.imwrite(f"{os.environ['RAW']}/{len(V):02d}.png",q)); q=cv2.resize(q,(640,round(640*q.shape[0]/q.shape[1])),interpolation=cv2.INTER_AREA); q=np.clip(255*np.power(q/255.0,.75),0,255).astype(np.uint8); cv2.putText(q,s,(8,18),0,.5,(90,255,140),1,cv2.LINE_AA); V.append(q)
    while len(V)%3: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+3]) for i in range(0,len(V),3)]),[1,88])
asyncio.run(main())
