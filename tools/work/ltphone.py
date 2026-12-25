# on a phone: is the button of the letter there, does a finger open it, is it still there after the page was loaded again; and the page of help
import asyncio,sys,time,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    out=sys.argv[1]; V=[]; bad=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:bad.append('[e] '+str(e)[:300])); cdp=await pg.context.new_cdp_session(pg)
        async def finger(x,y): await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]}); await asyncio.sleep(.06); await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        async def shot(): V.append(cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=90),np.uint8),1))
        async def mid(s): return await pg.evaluate("s=>{ const b=document.querySelector(s); if(!b) return null; const r=b.getBoundingClientRect(), c=getComputedStyle(b); return [r.left+r.width/2,r.top+r.height/2,r.width,c.display,c.visibility]; }",s)
        for _ in range(240):
            if await pg.evaluate("()=>{ const a=window.__game?.app; return !!(a&&a.book.mode!=='first'&&!a.G.hold&&a.letter?.ready); }"): break
            await asyncio.sleep(.5)
        print('before',await mid('#letter')); print(await pg.evaluate("()=>{ const a=window.__game.app, me=window.__game.me; const L=a.lift?.within?.(); if(L){ const o=a.lift.world(L,0,2.6); me.x=o[0]; me.z=o[1]; } a.HU.none=true; a.RUN.gone={woman:0}; a.G.mine(()=>a.letter.give()); return [a.touch,a.RUN.note,!!a.RUN.ring]; }")); await asyncio.sleep(4); await shot()
        for _ in range(120):
            m=await mid('#letter')
            if m[3]=='grid': break
            await asyncio.sleep(.4)
        print('with it',m,await pg.evaluate("window.__game.app.G.t"),await pg.evaluate("document.body.className")); await shot()
        await finger(m[0],m[1])
        for _ in range(120):
            if await pg.evaluate("()=>window.__game.app.HU.list.length"): break
            await asyncio.sleep(.3)
        await shot(); await asyncio.sleep(1.2); await shot(); print('opened',await pg.evaluate("()=>{ const a=window.__game.app; return [a.RUN.note,a.HU.list.map(b=>b.who+' '+(b.guide?.m||b.mode)),!!a.lift.at,a.letter.log]; }")); await asyncio.sleep(4); await shot(); print('while she is there',await mid('#letter'))
        print('kept',await pg.evaluate("()=>{ window.__game.app.save(); return localStorage.getItem('b4-maze2'); }"))
        await pg.evaluate("()=>{ const a=window.__game.app; }"); 
        # the page of help
        q=await mid('#halt'); await finger(q[0],q[1]); await asyncio.sleep(1.2); await shot(); q=await mid('[data-id=help]'); await finger(q[0],q[1]); await asyncio.sleep(.8); q=await mid('[data-tab=foes]'); await finger(q[0],q[1]); await asyncio.sleep(.8); await shot(); print('help',await pg.evaluate("()=>{ const d=document.getElementById('foes'), p=document.getElementById('page'); return [d.scrollHeight,d.clientHeight,p.scrollHeight,p.clientHeight]; }"))
        await pg.evaluate("()=>{ history.replaceState(null,'',location.pathname); location.reload(); }"); await asyncio.sleep(6)
        for _ in range(120):
            r=await pg.evaluate("()=>{ const a=window.__game?.app; return a?.RUN?[a.RUN.seed,a.RUN.note,a.RUN.gone]:null; }")
            if r: break
            await asyncio.sleep(.5)
        print('after loading again',r,'problems',bad)
    h,w=V[0].shape[:2]; C=3; s=840/w; V=[cv2.resize(a,(840,round(h*s)),interpolation=cv2.INTER_AREA) for a in V]; V+=[np.zeros_like(V[0])]*(-len(V)%C); cv2.imwrite(out,np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,88])
asyncio.run(main())
