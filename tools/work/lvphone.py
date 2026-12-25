# on a phone, in real time: the letters arrive and are put away with the button; somebody comes running, a finger holds one out; what follows. lvphone.py out.jpg who [seconds]
import asyncio,sys,time,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    out,who,sec=sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 40; V=[]; bad=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:bad.append('[e] '+str(e)[:300])); pg.on('console',lambda m:bad.append('[c] '+m.text[:300]) if m.type in('error','warning') and '404' not in m.text and 'GPU stall' not in m.text else None); cdp=await pg.context.new_cdp_session(pg)
        async def finger(x,y): await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]}); await asyncio.sleep(.06); await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        async def shot(): V.append(cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=90),np.uint8),1))
        async def mid(s): return await pg.evaluate("s=>{ const b=document.querySelector(s); if(!b) return null; const r=b.getBoundingClientRect(), c=getComputedStyle(b); return [r.left+r.width/2,r.top+r.height/2,r.width,c.display,c.visibility,b.hidden,b.textContent.trim()]; }",s)
        for _ in range(240):
            if await pg.evaluate("()=>{ const a=window.__game?.app; return !!(a&&a.book.mode!=='first'&&!a.G.hold&&a.letter?.ready&&a.BO.dressed); }"): break
            await asyncio.sleep(.5)
        print(await pg.evaluate("()=>{ const a=window.__game.app, me=window.__game.me; const L=a.lift?.within?.(); if(L){ const o=a.lift.world(L,0,3.2); me.x=o[0]; me.z=o[1]; } a.HU.none=true; a.G.mine(()=>a.letter.give()); return [a.touch,a.RUN.note,!!a.RUN.ring]; }")); t=time.time()
        while time.time()-t<60:
            v=await pg.evaluate("()=>window.__game.app.G.view?.t??null")
            if v is None: break
            if v>1.6 and len(V)<1: await shot(); q=await mid('#act'); print('the button',q); await finger(q[0],q[1])
            await asyncio.sleep(.2)
        print('looked at for',round(time.time()-t,1),'letter button',await mid('#letter')); await shot()
        await pg.evaluate("w=>{ const g=window.__game,a=g.app,me=g.me,HU=a.HU,G=a.G; HU.none=false; HU.tame=false; const n=HU.net; let p=null; for(let d=8;d>3&&!p;d-=.5){ const x=me.x+Math.sin(me.yaw)*d,z=me.z-Math.cos(me.yaw)*d; if(n.free(HU.player(),x,z)&&g.M.sees([me.x,1.2,me.z],[x,1.2,z],9)) p=[x,z]; } p??=n.pick(HU.player(),4,8,()=>Math.random()); const b=window.__b=HU.born(w,p[0],p[1],Math.atan2(me.x-p[0],-(me.z-p[1]))); me.ty=me.yaw=Math.atan2(p[0]-me.x,-(p[1]-me.z)); b.age=3; b.green=false; b.mode=w==='crawler'||w==='boxer'?'rush':'chase'; b.t=w==='woman'?4:0; b.sus=1; b.lost=0; b.last=[me.x,me.z]; b.goal2=[me.x,me.z]; b.hunted=true; b.sprint=G.t+9; b.ba=[b.yaw,-.1]; }",who)
        used=False; last=''; t=time.time(); g0=await pg.evaluate("window.__game.app.G.t")
        while time.time()-t<sec*8:
            s=await pg.evaluate("()=>{ const a=window.__game.app,b=window.__b,me=window.__game.me; return {t:a.G.t,d:Math.hypot(b.x-me.x,b.z-me.z),m:b.love?b.love.m:b.mode,left:a.letter.left(),say:document.getElementById('say').className==='on'?document.getElementById('say').textContent:'',scene:!!a.HU.scene,gone:!a.HU.list.includes(b),state:a.letter.state()}; }")
            if not used and s['d']<5: q=await mid('#letter'); await finger(q[0],q[1]); used=True; print('a finger on',q)
            if s['m']!=last or s['scene']: print(round(s['t']-g0,1),s); last=s['m']; await shot()
            if s['scene'] or s['gone'] or s['t']-g0>sec: break
            await asyncio.sleep(.05)
        print('after',round(time.time()-t),'s; problems',bad[:6])
    h,w=V[0].shape[:2]; C=3; s=840/w; V=[cv2.resize(a,(840,round(h*s)),interpolation=cv2.INTER_AREA) for a in V]; V+=[np.zeros_like(V[0])]*(-len(V)%C); cv2.imwrite(out,np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,88])
asyncio.run(main())
