# the switchboards of the second floor: powerpic.py out.jpg seed
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
INIT="""async seed=>{ const g=window.__game,{app,G,me,M,HU,BO}=g; if(!BO.C||!BO.dressed) await g.later(); app.RUN.seed=seed; app.RUN.lv=2; app.RUN.pw=0; app.RUN.gone={}; M.setSeed(seed,2); app.marks.fresh(); app.fresh(); G.hold=false; app.around(0,0); G.enter(true); HU.clear(); HU.mode='off'; G.view=null; app.lift.doors(); window.__light=()=>{ for(let k=0;k<6000&&g.bake.left();k++) g.bake.work(40); g.fin?.(); }; return app.power.list.map(p=>[p.i,p.j,p.o,p.s,+p.x.toFixed(2),+p.z.toFixed(2),p.on]); }"""
SEE="""async ([k,a,b,yaw,pitch,act,torch])=>{ const g=window.__game,{app,G,me,M,HU}=g,H=M.H,p=app.power.list[k], q=app.lift.world(p,a,b); Object.assign(me,{x:q[0],z:q[1],vx:0,vz:0}); me.yaw=me.ty=Math.atan2(p.x-me.x,-(p.z-me.z))+yaw; me.pitch=me.tp=pitch; g.torch(torch); app.around(Math.floor(me.x/H),Math.floor(me.z/H)); let t=0; if(act){ const o=app.power.offer(); if(!o) return 'no offer'; o.run(); while(t<act){ t+=1/60; G.step(1/60); g.settle(1/60); } } __light(); document.getElementById('say').className=act?'on':''; g.fix=1; window.__acc=4; app.around(Math.floor(me.x/H),Math.floor(me.z/H),true); g.look(); if(!act){ me.yaw=me.ty; } const r=g.draw(app.G.t); return [r.err,p.on,document.getElementById('say').textContent,app.power.offer()?.text,app.expo?.()]; }"""
async def main():
    V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); print(await pg.evaluate(INIT,int(sys.argv[2])))
        for name,a in (('far off',[0,1.2,7,.1,-.03,0,0]),('before it, torch',[0,.15,1.2,0,-.16,0,1]),('before it, dark',[0,.15,1.5,0,-.12,0,0]),('lever up',[0,.15,1.2,0,-.16,5,0]),('after, from afar',[0,1.6,7.5,.1,-.03,0,0]),('behind one',[0,.2,1.2,3.1,-.04,0,0])):
            print(name,await pg.evaluate(SEE,a)); q=cv2.imdecode(np.frombuffer(await pg.screenshot(type='png'),np.uint8),1); q=cv2.resize(q,(800,round(800*q.shape[0]/q.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(q,name,(8,20),0,.5,(90,255,140),1,cv2.LINE_AA); V.append(q)
    while len(V)%2: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+2]) for i in range(0,len(V),2)]),[1,88])
if __name__=="__main__": asyncio.run(main())
