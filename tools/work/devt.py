# F1 and what it does: devt.py out.jpg
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:400])); pg.on('console',lambda m:print('[c]',m.text[:300]) if m.type in('error','warning') and '404' not in m.text else None); V=[]
        async def shot(): a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=92),np.uint8),1); V.append(a)
        st="()=>{ const a=window.__game.app; return [a.book.mode,a.dev.on,a.G.hold,a.RUN.lv,a.RUN.ring,a.RUN.dev,!!a.gorgon.ready,a.RUN.head,a.RUN.mitt,a.HU.list.map(b=>b.who+':'+b.mode).join('+'),document.getElementById('dev')?.className,document.getElementById('say').textContent.slice(0,40),localStorage.getItem('b4-maze2')]; }"
        for _ in range(60):
            if await pg.evaluate("()=>{ const a=window.__game?.app; return !!(a&&a.book.mode!=='first'&&!a.G.hold); }"): break
            await asyncio.sleep(.5)
        print(await pg.evaluate(st)); await pg.keyboard.press('F1'); await asyncio.sleep(1); await shot(); print(await pg.evaluate(st))
        for _ in range(60):
            if await pg.evaluate("()=>document.getElementById('dev').className==='on'"): break
            await asyncio.sleep(1)
        await shot(); print(await pg.evaluate(st))
        async def press(t): r=await pg.evaluate("t=>{ const b=[...document.querySelectorAll('#dev button')].find(b=>b.textContent===t); if(!b) return 'no button '+t; b.click(); return t; }",t); await asyncio.sleep(.2); return r
        async def f1(): await pg.keyboard.press('F1'); await asyncio.sleep(.3)
        for step in sys.argv[2].split(';'):
            if step=='F1': await f1()
            elif step.startswith('~'): await asyncio.sleep(float(step[1:]))
            elif step=='!': await shot()
            else: print(await press(step))
            print('  ',step,await pg.evaluate(st))
    W=V[0].shape[1]; V+= [np.zeros_like(V[0])]*(-len(V)%2); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+2]) for i in range(0,len(V),2)]),[1,86])
asyncio.run(main())
