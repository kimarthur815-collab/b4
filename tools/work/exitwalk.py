# out and up the drive: exitwalk.py out.jpg seed "t,t,t…" (seconds of the walk; negative: that long before it, standing before the shutter while the eyes get used to it)
import asyncio,sys,cv2,numpy as np
sys.argv_=sys.argv; exec(open('/home/claude/work/exitpic.py').read().split('async def main')[0])
GO="""async t=>{ const g=window.__game,{app,G,me,M,HU}=g,X=app.exit,L=X.at; if(X.k!==1) X.k=1; const at=(a,b)=>app.lift.world(L,a,b); if(t<0){ const q=at(.2,2.6); Object.assign(me,{x:q[0],z:q[1],vx:0,vz:0}); me.yaw=me.ty=Math.atan2(-L.n,L.c); me.pitch=me.tp=0; for(let i=0;i<-t*60;i++) G.step(1/60); app.around(Math.floor(me.x/M.H),Math.floor(me.z/M.H),true); __light(); } else { if(!X.walk){ G.hold=true; window.__w=0; X.walk={t:0,T:3.1,a:.2,b:-.12,yaw:Math.atan2(-L.n,L.c),done(){}}; me.yaw+=.5; me.pitch=-.2; } while(__w<t){ __w+=1/60; G.step(1/60); g.settle(1/60); } } document.getElementById('say').className=''; g.fix=1; window.__acc=6; g.look(); const r=g.draw(app.G.t); return [r.err,app.gl.getError(),me.eye?.toFixed(2),me.pitch.toFixed(2)]; }"""
async def main():
    V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); pg.on('console',lambda m:print('[c]',m.text[:300]) if m.type in('error','warning') else None); print(await pg.evaluate(INIT,int(sys.argv[2])))
        for t in sys.argv[3].split(','): print(t,await pg.evaluate(GO,float(t))); q=cv2.imdecode(np.frombuffer(await pg.screenshot(type='png'),np.uint8),1); V.append(cv2.resize(q,(800,round(800*q.shape[0]/q.shape[1])),interpolation=cv2.INTER_AREA))
    while len(V)%2: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+2]) for i in range(0,len(V),2)]),[1,88])
asyncio.run(main())
