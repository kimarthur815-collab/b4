# the card game: dl.py out.jpg "js that sets the scene (gets U=app.deal, D=U.debug())" "seconds" [columns] : one picture for every moment
# env BIG: how wide one picture gets; GAMMA: how much brighter; CUT=x0,y0,x1,y1 part of the picture (0..1); DT: step; KEEP=1: go on from where it stands
import asyncio,os,sys,cv2,numpy as np
from playwright.async_api import async_playwright
BIG=int(os.environ.get('BIG','640')); GAMMA=float(os.environ.get('GAMMA','.80')); CUT=os.environ.get('CUT'); DT=float(os.environ.get('DT','.01666667'))
INIT="""async js=>{ const g=window.__game,app=g.app,HU=app.HU,G=app.G,me=g.me; if(!app.came){ await app.beings(); app.came=true; } app.RUN.ring=true; await app.hidden(); if(!app.BO.C||!app.BO.dressed) await g.later?.(); HU.quiet=true; for(const b of [...HU.list]) HU.gone(b,'x'); G.hold=false; G.dark=false; G.view=null; const U=app.deal; if(!U.ready) await U.load(); if(U.on) U.end(); U.silent=!!window.__silent; U.met=!!window.__met; let done=null; const f=document.getElementById('floor'); if(f){ f.className=''; f.innerHTML=''; } U.bout('cover',()=>{}).then(r=>{ window.__won=r; }); for(let i=0;i<50&&!U.on;i++) await new Promise(r=>setTimeout(r,40)); U.shut=false; window.__tt=0; window.__won=undefined; const D=U.debug(); try{ await (new (Object.getPrototypeOf(async function(){}).constructor)('U','D','app','G','me',js))(U,D,app,G,me); }catch(e){ return 'JS '+e.stack; } return [U.on,U.ready,D.A&&[D.A.L,D.A.w],app.gl.getError()]; }"""
STEP="""async ([to,dt,js])=>{ const g=window.__game,app=g.app,U=app.deal; const e=[]; if(js) try{ e.push(await (new Function('U','D','app',js))(U,U.debug(),app)); }catch(x){ e.push('JS '+x); } try{ let k=0; while(window.__tt<to-1e-6){ window.__tt+=dt; g.walk(dt); if(window.__auto) window.__auto(U,U.debug());{ const h_=U.H; if(h_.more&&h_.done()&&h_.since>(window.__read??.6)) h_.hop=true; }  U.step(dt); app.hands?.step(dt); g.settle(dt); g.look(); if(++k%30===0) await 0; } }catch(x){ e.push(String(x.stack).slice(0,600)); } const D=U.debug(); return [window.__tt.toFixed(2),(D.S.a?.who||'-')+'/'+(D.S.b?.who||'-'),D.Q.filter(Boolean).length+' flat',U.H?.mode||'',(U.H?.text||'').slice(0,40),...e]; }"""
SEEN="""()=>{ const g=window.__game,app=g.app; g.fix=1; window.__acc=8; g.look(); const r=g.draw(app.G.t); return [r.err,app.gl.getError(),g.stat?.t]; }"""
async def main():
    out,js,ts=sys.argv[1],sys.argv[2],[float(v) for v in sys.argv[3].split(',')]; C=int(sys.argv[4]) if len(sys.argv)>4 else 3; each=sys.argv[5] if len(sys.argv)>5 else ''; V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:400])); pg.on('console',lambda m:print('[c]',m.text[:400]) if m.type in('error','warning') else None)
        await pg.evaluate("([a,b])=>{ window.__silent=a; window.__met=b; }",[bool(os.environ.get('SILENT')),bool(os.environ.get('MET'))])
        if not os.environ.get('KEEP'): print(await pg.evaluate(INIT,js))
        for t in ts:
            r=await pg.evaluate(STEP,[t,DT,each]); s=await pg.evaluate(SEEN); print(r,s if s[0] or s[1] else '')
            a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=93),np.uint8),1); h,w=a.shape[:2]
            if CUT: x0,y0,x1,y1=[float(v) for v in CUT.split(',')]; a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]; h,w=a.shape[:2]
            V.append(cv2.resize(a,(BIG,round(BIG*h/w)),interpolation=cv2.INTER_AREA if BIG<w else cv2.INTER_NEAREST))
    while len(V)%C: V.append(np.zeros_like(V[0]))
    v=np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]); v=np.clip(255*np.power(v/255.0,GAMMA),0,255).astype(np.uint8); cv2.imwrite(out,v,[1,88])
asyncio.run(main())
