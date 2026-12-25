# the second time: is there a button to skip what has been read, and does it stop where one has to answer? again.py out.jpg W H first second
import asyncio,sys,time,cv2,numpy as np
from playwright.async_api import async_playwright
SLOW="{ const st=window.setTimeout.bind(window); window.__k=.2; window.setTimeout=(f,t,...a)=>st(f,(t||0)*window.__k,...a); }"
async def main():
    out,W,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); V=[]; bad=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required','--use-angle=swiftshader','--enable-unsafe-swiftshader']); c=await b.new_context(viewport={'width':W,'height':H}); pg=await c.new_page(); await pg.add_init_script(SLOW); pg.on('pageerror',lambda e:bad.append(str(e)[:300])); await pg.goto('file:///home/claude/vn/out/novel.html')
        for run,plan in enumerate((sys.argv[4],sys.argv[5])):
            plan=[int(x)-1 for x in plan]; await pg.evaluate("v=>{window.__k=v}",[.2,1][run]); await pg.click('#go button'); await pg.wait_for_function("document.querySelector('#novel.open')",timeout=60000); t0=time.time(); seen=[]
            while time.time()-t0<150:
                s=await pg.evaluate("(()=>{ const n=document.querySelector('#novel'); if(!n) return null; const k=n.querySelector('[data-k=skip]'); return [n.className,n.querySelector('.say').textContent,!!n.querySelector('.more.on'),!!n.querySelector('.pick.on button'),!!k,k?.getAttribute('aria-pressed')]; })()")
                if s is None: break
                cls,line,more,pick,has,on=s
                if pick: 
                    seen.append(('ask',round(time.time()-t0,1),on)); V.append(cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=88),np.uint8),1)); await asyncio.sleep(.2); B=await pg.query_selector_all('#novel .pick button'); await B[plan.pop(0)].click(); await pg.wait_for_function("!document.querySelector('#novel .pick button')",timeout=9000); continue
                if more and 'asks' not in cls and 'talks' in cls:
                    if run and has and on!='true': await pg.click('[data-k=skip]'); seen.append(('skip',line[:14])); await asyncio.sleep(.1); s2=await pg.evaluate("document.querySelector('[data-k=skip]')?.getAttribute('aria-pressed')"); 
                    elif not run or on!='true': await pg.keyboard.press('Space')
                    if run and has:
                        s2=await pg.evaluate("document.querySelector('[data-k=skip]')?.getAttribute('aria-pressed')")
                        if s2!='true': await pg.keyboard.press('Space')
                await asyncio.sleep(.03)
            print('run',run+1,'button',has if s else '-',round(time.time()-t0,1),'s',await pg.evaluate("document.querySelector('#go small').textContent"),seen)
        print('problems',bad); await b.close()
    cv2.imwrite(out,np.vstack([np.hstack([cv2.resize(a,(480,270)) for a in V[i:i+4]]) for i in range(0,len(V)-len(V)%4,4)]),[1,88])
asyncio.run(main())
