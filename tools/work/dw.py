# the card game, stopped at chosen moments: dw.py outdir setup.js "name::condition::extra seconds" ... | every condition is asked after every step (U, D=U.debug(), H=U.H, t); a picture is taken when it is true
# env DT, MAX (seconds of play at most between two pictures), SHOW=columns to put them all on one sheet (out dir/sheet.jpg), BIG, FAST=1: draw nothing between
import asyncio,os,sys,cv2,numpy as np
from playwright.async_api import async_playwright
src=open('/home/claude/work/dl.py').read().split('async def main')[0]; exec(src)
RUN="""async ([cond,extra,dt,max])=>{ const g=window.__game,app=g.app,U=app.deal,H=U.H; const f=new Function('U','D','H','t','app','return ('+cond+')'); let t=0,left=-1,k=0; const e=[]; try{ while(t<max){ t+=dt; window.__tt=(window.__tt||0)+dt; g.walk(dt); if(window.__auto) window.__auto(U,U.debug());{ const h_=U.H; if(h_.more&&h_.done()&&h_.since>(window.__read??.6)) h_.hop=true; }  U.step(dt); app.hands?.step(dt); g.settle(dt); g.look(); if(++k%30===0) await 0; if(window.__won!==undefined&&cond!=='window.__won!==undefined'){ e.push('OVER '+window.__won); break; } if(left>=0){ left-=dt; if(left<=0) break; } else if(f(U,U.debug(),H,t,app)){ left=extra; if(extra<=0) break; } } }catch(x){ e.push(String(x.stack).slice(0,500)); } const D=U.debug(); return [window.__tt.toFixed(1),t<max?'':'TIMEOUT',(D.S.a?.who||'-')+'/'+(D.S.b?.who||'-'),H.mode,(H.text||'').slice(0,44),...e]; }"""
async def main():
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); js=open(sys.argv[2]).read(); L=[a.split('::') for a in sys.argv[3:]]; V=[]; C=int(os.environ.get('SHOW','2'))
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:400])); pg.on('console',lambda m:print('[c]',m.text[:400]) if m.type in('error','warning') else None)
        S=[float(v) for v in os.environ['SCREEN'].split(',')] if os.environ.get('SCREEN') else None; cd=await pg.context.new_cdp_session(pg)
        if S: await cd.send('Emulation.setDeviceMetricsOverride',{'width':int(S[0]),'height':int(S[1]),'deviceScaleFactor':S[2],'mobile':len(S)>3 and S[3]>0})
        async def snap(path):
            if not S: return await pg.screenshot(path=path)
            import base64; open(path,'wb').write(base64.b64decode((await cd.send('Page.captureScreenshot',{'format':'png'}))['data']))
        await pg.evaluate("([a,b])=>{ window.__silent=a; window.__met=b; }",[bool(os.environ.get('SILENT')),bool(os.environ.get('MET'))])
        if not os.environ.get('KEEP'): print(await pg.evaluate(INIT,js)); await pg.evaluate("()=>{ const g=window.__game; g.walk(.016); g.app.deal.step(.016); g.look(); g.draw(g.app.G.t); }")
        for n,c,*x in L:
            r=await pg.evaluate(RUN,[c,float(x[0]) if x else 0,DT,float(os.environ.get('MAX','40'))]); s=await pg.evaluate(SEEN); print(n,r,s if s[0] or s[1] else ''); await snap(f'{out}/{n}.png'); a=cv2.imread(f'{out}/{n}.png'); h,w=a.shape[:2]; V.append(a if BIG>=w else cv2.resize(a,(BIG,round(BIG*h/w)),interpolation=cv2.INTER_AREA))
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite(f'{out}/sheet.jpg',np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,90])
asyncio.run(main())
