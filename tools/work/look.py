# what one has been given is looked at: look.py out.jpg "letter,gorgon,hammer,burst,fists" "seconds" [columns]
import asyncio,os,sys,cv2,numpy as np; BIG=int(os.environ.get("BIG","560"))
from playwright.async_api import async_playwright
sys.path.insert(0,'/home/claude/work'); src=open('/home/claude/work/lv.py').read(); INIT=src.split('INIT="""')[1].split('"""')[0]
GO="""([to])=>{ const g=window.__game,app=g.app,G=app.G; const e=[]; try{ while(window.__tt<to-1e-6){ window.__tt+=1/60; const dt=1/60*(app.slow||1); if(!G.hold) g.walk(dt); G.step(dt); app.hands?.step(dt); g.settle(1/60); g.look(); } }catch(x){ e.push(String(x.stack).slice(0,500)); } g.fix=1; window.__acc=6; g.look(); const r=g.draw(G.t); return [window.__tt.toFixed(2),G.view?G.view.of+' '+G.view.t.toFixed(2):'-','stuck '+(app.stuck||0).toFixed(2),document.getElementById('found').className+':'+document.getElementById('found').textContent,document.getElementById('say').className==='on'?document.getElementById('say').textContent:'',document.getElementById('act').hidden?'':document.getElementById('act').textContent,r.err,app.gl.getError(),...e]; }"""
async def main():
    out,L,ts=sys.argv[1],sys.argv[2].split(','),[float(v) for v in sys.argv[3].split(',')]; C=int(sys.argv[4]) if len(sys.argv)>4 else 4; V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); pg.on('console',lambda m:print('[c]',m.text[:300]) if m.type in('error','warning') else None)
        for it in L:
            print(it,await pg.evaluate(INIT,['guard','',9])); await pg.evaluate("it=>{ const g=window.__game,a=g.app; for(const b of [...a.HU.list]) a.HU.gone(b,'x'); window.__tt=0; a.G.mine(()=>it==='fists'?a.fists.give('boxer'):a[it].give()); }",it)
            for t in ts: await asyncio.sleep(.1); print('  ',await pg.evaluate(GO,[t])); await asyncio.sleep(.7); a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=92),np.uint8),1); h,w=a.shape[:2]; V.append(cv2.resize(a,(BIG,round(BIG*h/w)),interpolation=cv2.INTER_AREA))
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite(out,np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,90])
asyncio.run(main())
