# how long it takes somebody who reads at an ordinary pace: clock.py answers W H [out.jpg: pictures of the way down in real time]
import asyncio,sys,time,os,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    plan=[int(c)-1 for c in sys.argv[1]]; W,H=int(sys.argv[2]),int(sys.argv[3]); out=sys.argv[4] if len(sys.argv)>4 else None; V=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required','--use-angle=swiftshader','--enable-unsafe-swiftshader']); c=await b.new_context(viewport={'width':W,'height':H}); pg=await c.new_page(); await pg.goto('file://'+os.environ.get('PAGE','/home/claude/vn/out/novel.html')); await pg.click('#go button'); await pg.wait_for_function("document.querySelector('#novel.open')",timeout=60000); t0=time.time(); last=None; since=0; n=0
        ST="(()=>{ const n=document.querySelector('#novel'); if(!n) return null; return [n.className,n.querySelector('.say').textContent,!!n.querySelector('.more.on'),!!n.querySelector('.pick.on button'),__novel.state().at]; })()"
        while time.time()-t0<260:
            s=await pg.evaluate(ST)
            if s is None: break
            cls,line,more,pick,at=s
            if out and ('leaves' in cls or 'flick' in cls or ('talks' not in cls and at)): V.append(cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=90),np.uint8),1)); await asyncio.sleep(.05); continue
            if pick: await asyncio.sleep(2.0); B=await pg.query_selector_all('#novel .pick button'); await B[plan.pop(0)].click(); await pg.wait_for_function("!document.querySelector('#novel .pick button')",timeout=9000); last=None; continue
            if more and 'asks' not in cls and 'talks' in cls:
                if line!=last: last=line; since=time.time(); n+=1
                elif time.time()-since>.55+len(line)*.028: await pg.keyboard.press('Space'); since=time.time()+9; 
            else: last=None
            await asyncio.sleep(.04)
        print('lines',n,'| seconds',round(time.time()-t0,1)); await b.close()
    if V:
        w=420; P=[cv2.resize(a,(w,round(w*H/W)),interpolation=cv2.INTER_AREA) for a in V]; C=6
        while len(P)%C: P.append(np.zeros_like(P[0]))
        cv2.imwrite(out,np.vstack([np.hstack(P[i:i+C]) for i in range(0,len(P),C)]),[1,88]); print(len(V),'pictures')
asyncio.run(main())
