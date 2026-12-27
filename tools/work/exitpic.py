# the shutter of the last floor: exitpic.py out.jpg seed 'k:a:b:yaw:pitch[:hold[:torch]]',... : how far it is up, where one stands (metres along it, before it), where one looks (0: at it), seconds of winding
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
INIT="""async seed=>{ const g=window.__game,{app,G,me,M,HU,BO}=g; if(!BO.C||!BO.dressed) await g.later(); app.RUN.seed=seed; app.RUN.lv=3; app.RUN.gone={}; M.setSeed(seed,3); app.marks.fresh(); app.fresh(); G.hold=false; app.around(0,0); G.enter(true); HU.clear(); HU.mode='off'; G.view=null; app.lift.doors(); await app.exit.load(); window.__light=()=>{ for(let k=0;k<6000&&g.bake.left();k++) g.bake.work(40); g.fin?.(); }; const L=app.exit.at; return [L&&[L.i,L.j,L.o,L.s,+L.x.toFixed(2),+L.z.toFixed(2),L.steps],app.exit.log.map(l=>l.join(' ')),app.exit.ready]; }"""
SEE="""async ([k,a,b,yaw,pitch,hold,torch])=>{ const g=window.__game,{app,G,me,M,HU}=g,H=M.H,X=app.exit,L=X.at, q=app.lift.world(L,a,b); g.turnTorch(!!torch); Object.assign(me,{x:q[0],z:q[1],vx:0,vz:0}); me.yaw=me.ty=Math.atan2(-L.n,L.c)+yaw; me.pitch=me.tp=pitch; if(k!==X.k){ X.k=k; } X.walk=null; app.around(Math.floor(me.x/H),Math.floor(me.z/H)); for(let n=0;n<3;n++) G.step(1/60); if(hold){ X.hold=true; let t=0; while(t<hold){ t+=1/60; X.hold=true; G.step(1/60); g.settle(1/60); } } app.around(Math.floor(me.x/H),Math.floor(me.z/H),true); __light(); document.getElementById('say').className=''; g.fix=1; window.__acc=4; g.look(); const r=g.draw(app.G.t); return [r.err,X.k.toFixed(2),X.offer()?.text,HU.list.map(b=>b.who)]; }"""
async def main():
    V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); print(await pg.evaluate(INIT,int(sys.argv[2])))
        for s in sys.argv[3].split(','):
            a=[float(v) for v in s.split(':')]; print(s,await pg.evaluate(SEE,a+[0]*(7-len(a)))); q=cv2.imdecode(np.frombuffer(await pg.screenshot(type='png'),np.uint8),1); q=cv2.resize(q,(800,round(800*q.shape[0]/q.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(q,s,(8,20),0,.5,(90,255,140),1,cv2.LINE_AA); V.append(q)
    while len(V)%2: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+2]) for i in range(0,len(V),2)]),[1,88])
if __name__=="__main__": asyncio.run(main())
