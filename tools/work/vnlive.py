# the drawn scene inside the real game: from the hidden menu, with the mouse or a finger, to its end or out of the middle
import asyncio,sys,time,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    global PG
    out,T=sys.argv[1],sys.argv[2]=='1'; V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; PG=pg; t0=time.time(); bad=[]; pg.on('pageerror',lambda e:bad.append('[e] '+str(e)[:400])); pg.on('console',lambda m:bad.append('[c] '+m.text[:300]) if m.type in('error','warning') and '404' not in m.text and 'GPU stall' not in m.text else None)
        async def shot(n):
            print(round(time.time()-t0,1),n,flush=True); d=await pg.screenshot(type='jpeg',quality=92); V.append((n,cv2.imdecode(np.frombuffer(d,np.uint8),1)))
        st="()=>{ const a=window.__game.app; return JSON.stringify({mode:a.book.mode,dev:a.dev.on,hold:a.G.hold,read:a.G.read,dark:!!a.G.dark,menu:a.book.on,rest:!!a.snd.rest,snd:a.snd.on,body:document.body.className,novel:!!document.getElementById('novel'),line:document.querySelector('#novel .say')?.textContent,who:a.HU.list.map(b=>b.who+':'+b.mode).join('+'),t:+a.G.t.toFixed(1),lock:!!document.pointerLockElement}); }"
        W,H=await pg.evaluate("[innerWidth,innerHeight]"); up=H>W; cdp=await pg.context.new_cdp_session(pg)
        async def finger(x,y):
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]}); await asyncio.sleep(.07); await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        async def hit(sel,k=0):
            q=await pg.evaluate("([s,k])=>{ const b=document.querySelectorAll(s)[k]; if(!b) return null; const r=b.getBoundingClientRect(); return [r.left+r.width/2,r.top+r.height/2]; }",[sel,k])
            if not q: print('nothing there:',sel); return False
            await (finger(*q) if T else pg.mouse.click(*q)); return True
        for _ in range(80):
            if await pg.evaluate("()=>{ const a=window.__game?.app; return !!(a&&a.book.mode!=='first'&&!a.G.hold); }"): break
            await asyncio.sleep(.5)
        async def open_():
            if T: await hit('#devb')
            else: await pg.keyboard.press('F1')
            for _ in range(120):
                if await pg.evaluate("()=>document.getElementById('dev')?.className==='on'"): break
                await asyncio.sleep(.5)
            await asyncio.sleep(.3); await shot('list'); k=await pg.evaluate("()=>[...document.querySelectorAll('#dev button')].findIndex(b=>b.textContent.startsWith('비주얼노벨'))"); await hit('#dev button',k); await pg.wait_for_function("document.querySelector('#novel.open')",timeout=25000)
        async def line(): await pg.wait_for_function("t=>{ const p=document.querySelector('#novel .say'); return document.querySelector('#novel .more.on')&&p.textContent&&p.textContent!==t; }",arg=line.last,timeout=25000); line.last=await pg.evaluate("document.querySelector('#novel .say').textContent")
        async def tap():
            q=(W*.5,H*.86) if not up else (W*.14,H*.5)
            await (finger(*q) if T else pg.mouse.click(*q))
        line.last=''; await open_(); print('open ',await pg.evaluate(st)); await line(); await shot('1')
        for k in('n','e','m','v'): await pg.keyboard.press(k)
        await asyncio.sleep(.3); print('keys ',await pg.evaluate(st)); await tap(); await line(); await tap(); await line(); await tap(); await line(); await tap(); await line(); await pg.wait_for_function("document.querySelector('#novel .pick.on button')"); await asyncio.sleep(.8); await shot('ask'); await hit('#novel .pick button',int(sys.argv[3])); await asyncio.sleep(1.6); await shot('love')
        print('love ',await pg.evaluate(st)); await line(); await tap(); await line(); await tap(); await line(); await tap(); await line(); await asyncio.sleep(1.2); await shot('end'); await tap(); await pg.wait_for_function("!document.querySelector('#novel')",timeout=30000); await asyncio.sleep(.25); await shot('back'); await asyncio.sleep(1.2); await shot('back2'); print('over ',await pg.evaluate(st)); await asyncio.sleep(1); print('later',await pg.evaluate(st))
        # out of the middle of it
        line.last=''; await open_(); await line(); await tap(); await asyncio.sleep(.4); await (hit('#novel .out') if T else pg.keyboard.press('Escape')); await pg.wait_for_function("!document.querySelector('#novel')",timeout=30000); await asyncio.sleep(1); print('left ',await pg.evaluate(st)); print('problems',bad[:8])
    C=2; h,w=V[0][1].shape[:2]; s=min(1,1280/w); V=[cv2.resize(a,(round(w*s),round(h*s)),interpolation=cv2.INTER_AREA) for _,a in V]; V+=[np.zeros_like(V[0])]*(-len(V)%C); cv2.imwrite(out,np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,88])
async def safe():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; await pg.screenshot(path='/home/claude/t/stuck.jpg',type='jpeg'); print(await pg.evaluate("()=>JSON.stringify([document.getElementById('dev')?.className,document.querySelector('#novel')?.className,document.querySelector('#novel .say')?.textContent,document.querySelector('#novel .more')?.className,document.querySelector('#novel .pick')?.className,window.__game?.app.G.hold])"))
try: asyncio.run(main())
except Exception as e:
    import traceback; print([f'{f.name}:{f.lineno}' for f in traceback.extract_tb(e.__traceback__) if 'vnlive' in f.filename],str(e)[:200]); asyncio.run(safe())
