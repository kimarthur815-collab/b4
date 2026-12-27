# the wet woman in the lane, seen from several places: lanepic.py out.jpg seed 'd:pitch[:off],...' [who] : metres before her (negative: behind her), how far down one looks
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
INIT="""async ([seed,who])=>{ const g=window.__game,{app,G,me,M,HU,BO}=g,H=M.H; if(!BO.C||!BO.dressed) await g.later(); app.RUN.seed=seed; app.RUN.lv=1; app.RUN.gone={}; M.setSeed(seed,1); app.marks.fresh(); app.fresh(); G.hold=false; G.enter(true); HU.clear(); HU.mode='auto'; HU.none=false; HU.quiet=false; HU.scene=null; G.view=null; app.lift.doors(); for(let j=-13;j<13;j++) for(let i=-13;i<13;i++) app.cellAt(i,j); g.set({x:1.2,z:3.4}); app.around(0,0); for(let k=0;k<4;k++) G.step(1/30); app.lift.at||app.lift.place(8,12); let b=null; for(let q=0;q<30&&!b;q++){ for(let k=0;k<12;k++) G.step(1/30); HU.clear(); HU.barred=-1; app.guide.off(true); G.next=0; app.lift.at.lain=0; app.lift.call(); b=HU.list.find(b=>b.lane); } return b?[b.x,b.z,b.yaw,b.lane.v,b.lane.s]:['nobody',HU.list.map(b=>b.who),app.guide.on?.P.length]; }"""
SEE="""async ([d,p,off])=>{ const g=window.__game,{app,G,me,M,HU}=g,H=M.H, b=HU.list.find(b=>b.lane), s=Math.sin(b.yaw), c=-Math.cos(b.yaw), L=M.inLane(b.x,b.z), k=L.v?'x':'z'; const o={x:b.x+s*d,z:b.z+c*d}; o[k]=L.c-(Math.abs(d)<1.3?b.lane.s*((b.lane.s>0?L.a:L.b)-.27):0); Object.assign(me,o,{vx:0,vz:0}); me.yaw=me.ty=Math.atan2(b.x-me.x,-(b.z-me.z))+(off||0); me.pitch=me.tp=p; HU.next=1e9; app.around(Math.floor(me.x/H),Math.floor(me.z/H)); app.tilt=0; for(let n=0;n<4;n++) app.HU.step?.(1/60); b.g=0; b.touch=0; document.getElementById('say').className=''; for(let k=0;k<4000&&g.bake.left();k++) g.bake.work(40); g.fix=1; window.__acc=4; g.fin?.(); app.hands?.step(1/60); const r=g.draw(app.G.t); return [r.err,b.mode,Math.hypot(b.x-me.x,b.z-me.z).toFixed(2)]; }"""
async def main():
    V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); print(await pg.evaluate(INIT,[int(sys.argv[2]),'woman']))
        for s in sys.argv[3].split(','):
            q=[float(v) for v in s.split(':')]; print(s,await pg.evaluate(SEE,q+[0]*(3-len(q)))); a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='png'),np.uint8),1); a=cv2.resize(a,(800,round(800*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(a,s,(8,20),0,.5,(90,255,140),1,cv2.LINE_AA); V.append(a)
    while len(V)%2: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+2]) for i in range(0,len(V),2)]),[1,88])
if __name__=="__main__": asyncio.run(main())
