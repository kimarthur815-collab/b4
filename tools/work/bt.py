# the rhythm game by hand: bt.py out.jpg C "n:code;;…" W "{'miss':0.0}". a bot presses; miss: how many it lets go by
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
INIT="""async o=>{ const g=window.__game,app=g.app,HU=app.HU,G=app.G,me=g.me; if(!app.came){ await app.beings(); app.came=true; } app.RUN.ring=true; await app.hidden(); HU.quiet=true; for(const b of [...HU.list]) HU.gone(b,'x'); if(o.hard!==undefined) app.hard={...app.hard,id:o.hard}; g.set({x:6.0,z:5.2,yaw:1.2,ty:1.2,pitch:-.03,tp:-.03,vx:0,vz:0}); g.fix=1; await g.relight(); const Q=app.beat; if(Q.on) Q.end(); window.__res='-'; Q.bout('crawler',()=>{}).then(v=>window.__res=v); for(let i=0;i<200&&!Q.on;i++) await new Promise(r=>setTimeout(r,50)); window.__miss=o.miss||0; window.__tick=(n=1)=>{ for(let i=0;i<n;i++){ if(!Q.on) return i; g.walk(1/60); Q.step(1/60); app.hands?.step(1/60); g.settle(1/60); if(Q.m==='play') for(const q of Q.song.N) if(!q.s&&!q.x&&Q.v>=q.t-.01){ q.x=1; if(Math.random()>=window.__miss) Q.press(q.d); } } return n; }; return [Q.ready,Q.on,Q.far,Q.log,app.gl.getError()]; }"""
STEP="""async ([n,code])=>{ const g=window.__game,app=g.app,G=app.G,me=g.me,Q=app.beat; const err=[]; let k=0,ex; try{ k=window.__tick(n); if(code) ex=await eval('(async()=>{'+code+'})()'); }catch(e){ err.push(String(e.stack).slice(0,500)); } g.fix=1; window.__acc=4; const r=G.dark?{err:0}:g.draw(G.t); return [k,Q.m,'r'+Q.r,'pos '+(Q.pos||0).toFixed(2),'d '+(Q.d||0).toFixed(2),'hit '+Q.hits+' miss '+Q.miss,window.__res,document.getElementById('say').textContent.slice(0,30),document.getElementById('flower')?.textContent,r.err,ex,...err]; }"""
async def main():
    o=eval(sys.argv[5]) if len(sys.argv)>5 else {}; L=[x.split(':',1) for x in sys.argv[3].split(';;')]; C=int(sys.argv[2]); V=[]; W=int(sys.argv[4]) if len(sys.argv)>4 else 480
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:500])); pg.on('console',lambda m:print('[c]',m.text[:700]) if m.type in('error','warning') and '404' not in m.text else None); print(await pg.evaluate(INIT,o))
        for n,c in L:
            shot=not n.startswith('-'); print(flush=True,*[await pg.evaluate(STEP,[abs(int(n)),c])])
            if shot: a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=92),np.uint8),1); V.append(cv2.resize(a,(W,round(W*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA))
        print(await pg.evaluate("()=>window.__game.app.beat.log.slice(-14)"))
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,88])
asyncio.run(main())
