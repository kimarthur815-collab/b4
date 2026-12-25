# plays the page in a browser to its end and takes a picture of every line: try.py out.jpg W H dpr touch answers(like 1232) cols [keep these lines at full size, by number]
import asyncio,os,sys,time,cv2,numpy as np
from playwright.async_api import async_playwright
SLOW="{ const st=window.setTimeout.bind(window); window.__k=1; window.setTimeout=(f,t,...a)=>st(f,(t||0)*window.__k,...a); }"
async def main():
    out,W,H,D,T,plan,C=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5]=='1',[int(c)-1 for c in sys.argv[6]],int(sys.argv[7]); keep=[int(v) for v in sys.argv[8].split(',')] if len(sys.argv)>8 and sys.argv[8] else []; V=[]; bad=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required','--use-angle=swiftshader','--enable-unsafe-swiftshader']); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T); pg=await c.new_page(); await pg.add_init_script(SLOW); pg.on('pageerror',lambda e:bad.append(str(e)[:500])); pg.on('console',lambda m:bad.append(m.text[:300]) if m.type in('error','warning') else None)
        await pg.goto('file://'+os.environ.get('PAGE','/home/claude/vn/out/novel.html')); t0=time.time()
        async def shot(n):
            d=await pg.screenshot(type='jpeg',quality=93); V.append((n,cv2.imdecode(np.frombuffer(d,np.uint8),1)))
            if len(V)-1 in keep: open(f'{out[:-4]}_{len(V)-1}.jpg','wb').write(d)
        async def tap(): await (pg.touchscreen.tap(W*.5,H*.86) if T else pg.keyboard.press('Space'))
        await shot('start'); q='#go button'; await (pg.tap(q) if T else pg.click(q)); await pg.wait_for_function("document.querySelector('#novel.open')",timeout=60000); await pg.evaluate("window.__k=.45"); last=''; wakes=0; ended=False
        ST="(()=>{ const n=document.querySelector('#novel'); if(!n) return null; const s=n.querySelector('.say'); return [n.className,s.textContent,!!n.querySelector('.more.on'),!!n.querySelector('.pick.on button'),!!n.querySelector('.real.on'),n.querySelector('.real.on')?[...n.querySelectorAll('.real img')].findIndex(i=>i.style.opacity==='1'):-1,JSON.stringify(__novel.state())]; })()"; seen=set()
        while time.time()-t0<240:
            s=await pg.evaluate(ST)
            if s is None: ended=True; break
            cls,line,more,pick,real,k,st=s
            if 'cut' in cls:
                await pg.evaluate("window.__k=9")
                if real:
                    if k not in seen: seen.add(k); await shot(f'bite{k}')
                elif 'near' in cls and len([v for v in V if v[0]=='x3'])<3: await shot('x3')
                await asyncio.sleep(.02); continue
            if real:
                if 'g' not in seen: seen.add('g'); await shot('real')
                await asyncio.sleep(.02); continue
            if 'leaves' in cls or 'flick' in cls and 'talks' not in cls:
                k='leaves' if 'leaves' in cls else 'flick'
                if len([v for v in V if v[0]==k])<(3 if k=='leaves' else 6): await shot(k)
                await asyncio.sleep(.12); continue
            if 'wakes' in cls and wakes<3:
                if wakes==0: await asyncio.sleep(.35)
                wakes+=1; await shot('wake'); await asyncio.sleep(.25); continue
            if pick: await pg.wait_for_timeout(500); await shot('ask'); B=(await pg.query_selector_all('#novel .pick button'))[plan.pop(0)]; await (B.tap() if T else B.click()); await pg.wait_for_function("!document.querySelector('#novel .pick button')",timeout=9000); continue
            if more and line!=last and 'asks' not in cls and 'talks' in cls:
                await pg.wait_for_timeout(260); s2=await pg.evaluate(ST)
                if s2 and s2[3]: continue
                last=line; await shot(line); print(len(V)-1,st,flush=True); runs='runs' in (await pg.evaluate("document.querySelector('#novel .say')?.className||''"))
                if runs: await pg.wait_for_timeout(2600); await shot('runs')
                if (await pg.evaluate("!!document.querySelector('#novel .pick')&&document.querySelector('#novel').classList.contains('asks')")): continue
                await tap(); continue
            await asyncio.sleep(.06)
        print('over' if ended else 'NOT OVER',round(time.time()-t0,1),'s; the page says:',await pg.evaluate("document.querySelector('#go small').textContent"),'| problems',bad[:5]); await shot('after'); await b.close()
    h=V[0][1].shape[0]; w=V[0][1].shape[1]; s=(2560//C)/w; P=[cv2.resize(a,(2560//C,round(h*s)),interpolation=cv2.INTER_AREA) for _,a in V]
    while len(P)%C: P.append(np.zeros_like(P[0]))
    cv2.imwrite(out,np.vstack([np.hstack(P[i:i+C]) for i in range(0,len(P),C)]),[1,88])
asyncio.run(main())
