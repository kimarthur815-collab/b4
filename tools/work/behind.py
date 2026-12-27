# the tall one behind whoever winds up the shutter: behind.py out.jpg seed 'seconds:torch',...
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
sys.path.insert(0,'/home/claude/work'); from exitpic import INIT
GO="""async ([sec,torch,k0])=>{ const g=window.__game,{app,G,me,M,HU,walk}=g,H=M.H,X=app.exit,L=X.at; if(!L.p){ L.p=1; const q=app.lift.world(L,1.3,1.1); Object.assign(me,{x:q[0],z:q[1],vx:0,vz:0}); me.yaw=me.ty=Math.atan2(-L.n,L.c); app.around(Math.floor(me.x/H),Math.floor(me.z/H)); HU.mode='auto'; HU.quiet=false; if(k0) X.k=k0; } g.turnTorch(!!torch); const turn=async(a,p,s,hold)=>{ let t=0; while(t<s&&!HU.scene){ t+=1/30; if(a!==null){ let d=Math.atan2(Math.sin(a()-me.ty),Math.cos(a()-me.ty)); me.ty+=Math.max(-.3,Math.min(.3,d)); } if(p!==null) me.tp+=(p-me.tp)*.3; X.hold=!!hold&&X.find()!==null; g.look(); if(!G.hold) walk(1/30); G.step(1/30); g.settle(1/30); app.around(Math.floor(me.x/H),Math.floor(me.z/H)); } }; await turn(()=>Math.atan2(-L.n,L.c),null,.6,false); await turn(null,null,sec,true); const b=HU.list.find(b=>b.who==='long'); await turn(()=>b?Math.atan2(b.x-me.x,-(b.z-me.z)):0,0,.7,false); app.around(Math.floor(me.x/H),Math.floor(me.z/H),true); for(let k=0;k<6000&&g.bake.left();k++) g.bake.work(40); g.fin?.(); g.fix=1; window.__acc=4; g.look(); const r=g.draw(G.t); return [r.err,'k',X.k.toFixed(2),HU.list.map(b=>b.who+' '+Math.hypot(b.x-me.x,b.z-me.z).toFixed(1)),document.getElementById('say').textContent,X.log.slice(-3).map(l=>l.join(' '))]; }"""
async def main():
    V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); print(await pg.evaluate(INIT,int(sys.argv[2])))
        for s in sys.argv[3].split(','):
            a=[float(v) for v in s.split(':')]; print(s,await pg.evaluate(GO,a+[0]*(3-len(a)))); q=cv2.imdecode(np.frombuffer(await pg.screenshot(type='png'),np.uint8),1); q=cv2.resize(q,(800,round(800*q.shape[0]/q.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(q,s,(8,20),0,.5,(90,255,140),1,cv2.LINE_AA); V.append(q)
    while len(V)%2: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+2]) for i in range(0,len(V),2)]),[1,88])
if __name__=='__main__': asyncio.run(main())
