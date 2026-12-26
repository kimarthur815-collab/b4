import asyncio,sys
from playwright.async_api import async_playwright
AT="t=>{ const b=[...document.querySelectorAll('#dev button')].find(b=>b.textContent===t); const r=b.getBoundingClientRect(); return [r.x+r.width/2,r.y+r.height/2]; }"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; bad=[]; pg.on('pageerror',lambda e:bad.append(str(e)[:300]))
        async def open_():
            if not await pg.evaluate("()=>window.__game.app.dev.on"): await pg.keyboard.press('F1')
            for _ in range(100):
                if await pg.evaluate("()=>document.getElementById('dev').className==='on'"): break
                await asyncio.sleep(.3)
            await asyncio.sleep(.5)
        await open_(); await pg.screenshot(path='/home/claude/t/dev1.png'); await pg.mouse.click(*await pg.evaluate(AT,'도박꾼의 천')); await asyncio.sleep(3.5); print('the sheet',await pg.evaluate("()=>{ const a=window.__game.app; return [a.G.view?.name,a.RUN.cloth,a.dev.on]; }")); await pg.screenshot(path='/home/claude/t/dev3.png')
        await open_(); await pg.mouse.click(*await pg.evaluate(AT,'카드 싸움 (도박꾼)'))
        for _ in range(200):
            s=await pg.evaluate("()=>{ const a=window.__game.app; return [a.deal.on,+a.deal.T.toFixed(1),a.deal.H.text]; }")
            if s[0] and s[1]>3: break
            await asyncio.sleep(.4)
        print('the game ',s); await pg.screenshot(path='/home/claude/t/dev2.png'); await pg.evaluate("()=>window.__game.app.G.quit()"); await asyncio.sleep(5); print('after',await pg.evaluate("()=>{ const a=window.__game.app; return [a.deal.on,a.G.hold,a.RUN.cloth]; }"),'problems',bad)
asyncio.run(main())
