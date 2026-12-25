# pictures of the hand in the door: doorfilm.py out.jpg who press_after press_rate dist cols W "frames relative to the grab, comma separated" [touch text]
import asyncio,sys,json,time,cv2,numpy as np
from playwright.async_api import async_playwright
JS=open('/home/claude/work/doorfilm.js').read()
async def main():
    out,who=sys.argv[1:3]; wait,rate,dist=map(float,sys.argv[3:6]); C=int(sys.argv[6]); W=int(sys.argv[7]); want=[int(v) for v in sys.argv[8].split(',')]; seed=int(sys.argv[9]) if len(sys.argv)>9 else 5; end=sys.argv[10] if len(sys.argv)>10 else 'jam'
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]
        pg.on('pageerror',lambda e:print('[e]',str(e)[:600])); pg.on('console',lambda m:print('[c]',m.text[:400]) if m.type in('error','warning') and '404' not in m.text and 'GPU stall' not in m.text else None)
        await pg.evaluate(JS); o={'who':who,'wait':wait,'rate':rate,'dist':dist,'seed':seed,'lv':0,'end':end}
        # the first time only to see when it happens, the second time with pictures: chance must fall the same way
        await pg.evaluate("()=>{ window.__rnd=window.__rnd||Math.random; window.__sd=s=>{ let a=s; Math.random=()=>{ a|=0; a=a+0x6D2B79F5|0; let t=Math.imul(a^a>>>15,1|a); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; }; }; }")
        SET="""async o=>{ const D=window.D; window.__sd(o.seed); const s=await D.setup(o); if(typeof s==='string') return s; window.__sd(o.seed+7); D.run(); D.pt=0; D.n=0; D.rec.length=0; D.gone=false; D.caught=''; return s; }"""
        STEP="""([o,n])=>{ const D=window.D,app=window.__game.app; const n0=Math.round(o.wait*60); let r=null; for(let i=0;i<n;i++){ if(D.n===n0&&!app.lift.ride) app.lift.go(); D.n++; r=D.steps(1,{press:o.rate}); } return [r&&r.m,r&&r.k,!!D.caught]; }"""
        s=await pg.evaluate(SET,o); print(s)
        at=None; was=False
        for i in range(60*9):
            r=await pg.evaluate(STEP,[o,1])
            if r[0]=='jam': was=True
            if r[0]==end or end=='out' and r[0]=='shut' and was: at=i; break
        if at is None: print('never',r); return
        print(end,'begins at frame',at); await pg.evaluate(SET,o); await pg.evaluate("async()=>{ await window.__game.relight(); }"); V=[]; now=-1
        for w in want:
            k=at+w-now
            if k>0: r=await pg.evaluate(STEP,[o,k]); now+=k
            d=await pg.evaluate("()=>{ const g=window.__game; window.__acc=4; g.fix=1; if(g.app.G.dark) return 'dark'; const r=g.draw(g.app.G.t); return r.err; }")
            a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=92),np.uint8),1); a=cv2.resize(a,(W,round(W*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(a,f'{w/60*1000:+.0f} ms {r[0]} k={r[1]}',(8,a.shape[0]-8),0,.45,(255,255,255),1,cv2.LINE_AA); V.append(a)
        while len(V)%C: V.append(np.zeros_like(V[0]))
        cv2.imwrite(out,np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,86])
asyncio.run(main())
