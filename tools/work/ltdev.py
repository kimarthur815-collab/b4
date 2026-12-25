# the letter out of the developer's list, and then opened with a click
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; bad=[]; pg.on('pageerror',lambda e:bad.append(str(e)[:300]))
        await asyncio.sleep(2); await pg.keyboard.press('F1'); await pg.wait_for_function("document.getElementById('dev')?.className==='on'",timeout=60000); await asyncio.sleep(.5); await pg.screenshot(path='/home/claude/t/d1.jpg',type='jpeg',quality=88)
        q=await pg.evaluate("()=>{ const b=[...document.querySelectorAll('#dev button')].find(b=>b.textContent.includes('러브레터')), r=b.getBoundingClientRect(); return [r.left+r.width/2,r.top+r.height/2]; }"); await pg.mouse.click(*q)
        for _ in range(60):
            await asyncio.sleep(.5)
            if await pg.evaluate("()=>{ const a=window.__game.app; return a.letter.seen&&!a.G.hold; }"): break
        await asyncio.sleep(3); await pg.screenshot(path='/home/claude/t/d2.jpg',type='jpeg',quality=88); await pg.mouse.click(640,330)
        for _ in range(60):
            await asyncio.sleep(.5)
            if await pg.evaluate("()=>!!window.__game.app.HU.guide()"): break
        await asyncio.sleep(1); await pg.screenshot(path='/home/claude/t/d3.jpg',type='jpeg',quality=88); print(await pg.evaluate("()=>{ const a=window.__game.app; return [a.RUN.note,a.HU.guide()?.who,a.HU.guide()?.guide.m,!!a.lift.at]; }"),bad)
asyncio.run(main())
