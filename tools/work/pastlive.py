# pastlive.py who,who W H touch out.jpg [sec,sec..] : the stories in real time in the page that reopen.sh has open: which words when, how many pictures a second, does a single touch leave it running, do two end it
import asyncio,sys,json,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    who=sys.argv[1].split(','); at=[float(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else [6,16,26,34]; V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300],flush=True)); pg.on('console',lambda m:print('[c]',m.text[:200],flush=True) if m.type in('error','warning') and '404' not in m.text else None)
        for w in who:
            await pg.evaluate("""w=>{ const a=window.__game.app; window.__r=null; window.__w=[]; let last='',n=0,on=0; const t0=performance.now(); const c=document.querySelector('#past canvas'); a.past.show(w).then(v=>window.__r=[v,a.past.last,+((performance.now()-t0)/1000).toFixed(1),n]); const f=()=>{ if(window.__r) return; requestAnimationFrame(f); if(!a.past.on) return; n++; const p=document.querySelector('#past .say'), s=p.classList.contains('on')?p.textContent:''; if(s!==last){ last=s; window.__w.push([+((performance.now()-t0)/1000).toFixed(2),s.slice(0,22)]); } }; f(); }""",w)
            t0=asyncio.get_event_loop().time()
            for s in at:
                await asyncio.sleep(max(0,s-(asyncio.get_event_loop().time()-t0))); im=await pg.screenshot(type='jpeg',quality=90); V.append(cv2.imdecode(np.frombuffer(im,np.uint8),1))
            for _ in range(300):
                if await pg.evaluate("()=>window.__r"): break
                await asyncio.sleep(.3)
            print(w,await pg.evaluate("()=>[window.__r,window.__w,document.getElementById('past').className]"),flush=True)
        # touches
        async def tap(k): await pg.evaluate("()=>dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true}))")
        await pg.evaluate("w=>{ window.__r=null; window.__game.app.past.show(w).then(v=>window.__r=[v,window.__game.app.past.last]); }",who[0]); await asyncio.sleep(3); await tap(1); await asyncio.sleep(.6); print('one touch',await pg.evaluate("()=>[window.__r,window.__game.app.past.on,document.querySelector('#past .hint').className,document.querySelector('#past .hint').textContent]")); im=await pg.screenshot(type='jpeg',quality=90); V.append(cv2.imdecode(np.frombuffer(im,np.uint8),1)); await asyncio.sleep(3.2); print('later',await pg.evaluate("()=>[window.__r,document.querySelector('#past .hint').className]")); await tap(1); await asyncio.sleep(.5); await tap(1); await asyncio.sleep(.8); print('two touches',await pg.evaluate("()=>[window.__r,window.__game.app.past.on,document.getElementById('past').className]"))
        n=len(at); V+= [V[-1]*0]*((-len(V))%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(V[i:i+n]) for i in range(0,len(V),n)]),[1,88])
asyncio.run(main())
