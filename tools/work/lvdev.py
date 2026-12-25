# the letters out of the developer's list: they are looked at, put away with E, and one is held out with a click. in real time
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; bad=[]; pg.on('pageerror',lambda e:bad.append(str(e)[:300]))
        for _ in range(240):
            if await pg.evaluate("()=>{ const a=window.__game?.app; return !!(a&&a.book.mode!=='first'&&!a.G.hold&&a.letter?.ready&&a.BO.dressed); }"): break
            await asyncio.sleep(.5)
        await pg.keyboard.press('F1'); await pg.wait_for_function("document.getElementById('dev')?.className==='on'",timeout=60000); await asyncio.sleep(.5); await pg.screenshot(path='/home/claude/t/d1.jpg',type='jpeg',quality=88)
        q=await pg.evaluate("()=>{ const b=[...document.querySelectorAll('#dev button')].find(b=>b.textContent.includes('러브레터')), r=b.getBoundingClientRect(); return [r.left+r.width/2,r.top+r.height/2]; }"); await pg.mouse.click(*q)
        for _ in range(100):
            await asyncio.sleep(.2)
            if (await pg.evaluate("()=>window.__game.app.G.view?.t??0"))>1.6: break
        await pg.screenshot(path='/home/claude/t/d2.jpg',type='jpeg',quality=88); print('looking',await pg.evaluate("()=>[window.__game.app.G.view?.t,document.getElementById('found').textContent,document.getElementById('act').textContent]")); await pg.keyboard.down('e'); await asyncio.sleep(.3); await pg.keyboard.up('e')
        for _ in range(100):
            await asyncio.sleep(.2)
            if await pg.evaluate("()=>!window.__game.app.G.view"): break
        await asyncio.sleep(2); print('put away',await pg.evaluate("()=>[window.__game.app.letter.state(),window.__game.app.letter.left(),!!document.pointerLockElement]")); await pg.mouse.click(640,330); await asyncio.sleep(.3); best=''
        for i in range(60):
            await asyncio.sleep(.25); s=await pg.evaluate("()=>window.__game.app.letter.state()")
            if s.startswith('offer'): best=s; 
            if best and i>6: break
            if i==20 and not best: await pg.mouse.click(640,330)
        await pg.screenshot(path='/home/claude/t/d3.jpg',type='jpeg',quality=88); print('held out:',best,'left',await pg.evaluate("()=>window.__game.app.letter.left()"),'problems',bad)
asyncio.run(main())
