# the way down, picture by picture, with the page's own clock stopped: way.py out.jpg W H
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
CLK="{ let now=1000, id=1, T=[], R=[]; const pn=performance.now.bind(performance); window.__go=async ms=>{ const to=now+ms; while(now<to){ now+=16.667; const Q=T.filter(t=>t.at<=now); T=T.filter(t=>t.at>now); for(const t of Q){ t.f(); if(t.every){ t.at=now+t.every; T.push(t); } } const L=R; R=[]; for(const f of L) f(now); for(const a of document.getAnimations()){ try{ a.pause(); a.currentTime=(a.currentTime||0)+16.667; }catch(e){} } await new Promise(r=>st0(r,0)); } }; const st0=window.setTimeout.bind(window); window.__hold=()=>{ window.setTimeout=(f,ms=0,...a)=>{ T.push({id:++id,at:now+ms,f:()=>f(...a)}); return id; }; window.clearTimeout=i=>{ T=T.filter(t=>t.id!==i); }; window.setInterval=(f,ms)=>{ T.push({id:++id,at:now+ms,every:ms,f}); return id; }; window.clearInterval=window.clearTimeout; window.requestAnimationFrame=f=>{ R.push(f); return ++id; }; }; }"
async def main():
    out,W,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); V=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required','--use-angle=swiftshader','--enable-unsafe-swiftshader']); c=await b.new_context(viewport={'width':W,'height':H}); pg=await c.new_page(); pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); await pg.add_init_script(CLK); await pg.goto('file:///home/claude/vn/out/novel.html'); await pg.evaluate("__hold()"); await pg.evaluate("document.querySelector('#go button').click()"); await asyncio.sleep(1.5)
        async def st(): return await pg.evaluate("(()=>{ const n=document.querySelector('#novel'); if(!n) return null; return [n.className,n.querySelector('.say').textContent,!!n.querySelector('.more.on'),!!n.querySelector('.pick.on button'),__novel.state().at]; })()")
        plan=[0,1,2,1]; watch=False; still=0
        for k in range(4000):
            s=await st()
            if s is None: break
            cls,line,more,pick,at=s
            if '지하주차장?' in line: watch=True
            if watch and '다 왔어요' in line and more: break
            if pick: await pg.evaluate("i=>document.querySelectorAll('#novel .pick button')[i].click()",plan.pop(0)); await pg.evaluate("__go(200)"); continue
            if more and 'asks' not in cls and 'talks' in cls:
                still+=1
                if not watch or still>3: await pg.keyboard.press('Space'); still=0
            if watch: await pg.evaluate("__go(140)"); a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=90),np.uint8),1); V.append(a)
            else: await pg.evaluate("__go(400)")
        await b.close()
    w=400 if W>H else 190; P=[cv2.resize(a,(w,round(w*H/W)),interpolation=cv2.INTER_AREA) for a in V]; Q=[P[0]]
    for a in P[1:]:
        if np.abs(a.astype(int)-Q[-1]).mean()>.6: Q.append(a)
    C=6 if W>H else 12; P=Q
    while len(P)%C: P.append(np.zeros_like(P[0]))
    cv2.imwrite(out,np.vstack([np.hstack(P[i:i+C]) for i in range(0,len(P),C)]),[1,88]); print(len(V),'pictures',len(P))
asyncio.run(main())
