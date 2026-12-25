import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,D,name=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; T=sys.argv[5]=='1'
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600]))
        await pg.add_init_script('window.__seed=48213;'); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("document.getElementById('menu').classList.contains('on')",timeout=60000); await pg.wait_for_timeout(1200)
        tap=(lambda s: pg.tap(s)) if T else (lambda s: pg.click(s))
        await pg.screenshot(path=f'shots/{name}_0.png'); await tap('[data-id=set]'); await pg.wait_for_timeout(900); await pg.screenshot(path=f'shots/{name}_1.png')
        await tap('[data-set=hard] button:nth-child(3)'); await tap('[data-set=shake] button:nth-child(1)'); await tap('[data-set=sound] button:nth-child(2)'); r=await J("(()=>{ const r=document.getElementById('sens').getBoundingClientRect(); return [r.x,r.y,r.width,r.height]; })()")
        x,y=r[0]+r[2]*.86,r[1]+r[3]/2
        if T: await pg.touchscreen.tap(x,y)
        else: await pg.mouse.click(x,y)
        await pg.wait_for_timeout(300); await pg.screenshot(path=f'shots/{name}_2.png'); print('stored',await J("localStorage.getItem('b4-set')+' sound '+localStorage.getItem('b4-sound')"),'level',await J("document.getElementById('level').textContent"),'page',await J("document.getElementById('menu').dataset.page"),r)
        if not T:
            await pg.keyboard.press('ArrowDown'); await J("document.getElementById('sens').focus()"); await pg.keyboard.press('ArrowLeft'); await pg.keyboard.press('ArrowLeft'); print('keys',await J("localStorage.getItem('b4-set')")); await pg.keyboard.press('KeyM'); print('M',await J("localStorage.getItem('b4-sound')")); await pg.keyboard.press('Escape'); print('page after Esc',await J("document.getElementById('menu').dataset.page||'none'"))
        await pg.reload(); await pg.wait_for_function("document.getElementById('menu').classList.contains('on')",timeout=60000); await pg.wait_for_timeout(400); print('after reload',await J("document.getElementById('level').textContent")); print('problems',bad); await b.close()
asyncio.run(main())
