# mouse and keyboard: a saved game, another number from the first screen, Esc: t_flow2.py W H name
import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600]))
        await pg.add_init_script("if(!sessionStorage.x){ sessionStorage.x=1; localStorage.setItem('b4-maze2',JSON.stringify({seed:48213,lv:2,t:500,n:1})); }"); t=time.time(); await pg.goto(f'http://127.0.0.1:{port}/index.html')
        J=lambda s: pg.evaluate(s)
        async def shot(n): await pg.screenshot(path=f'shots/{name}_{n}.png',timeout=120000)
        st="[document.getElementById('go').innerText.replace(/\\n/g,' '),document.getElementById('menu').className,document.getElementById('front').className,document.getElementById('front').hidden,document.body.className,!!document.pointerLockElement].join(' | ')"
        await pg.wait_for_function("document.getElementById('menu').classList.contains('on')",timeout=60000); await pg.wait_for_timeout(1500); print('menu',await J("document.getElementById('list').innerText.replace(/\\n/g,' / ')")); await shot('0saved')
        await pg.keyboard.press('ArrowDown'); await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(300); print('focus',await J("document.activeElement?.dataset?.id"))
        await pg.click('[data-id=num]'); await pg.click('#other'); await pg.wait_for_timeout(300)
        for d in '777': await pg.keyboard.press('Digit'+d)
        await pg.wait_for_timeout(300); print('typed',await J("document.getElementById('typed').textContent+' '+document.getElementById('goto').disabled+' '+document.getElementById('goto').innerText")); await shot('1pad'); await pg.click('#goto')
        for k in range(26):
            await pg.wait_for_timeout(1500); s=await J(st); print(round(time.time()-t,1),s)
            if '| true |' in s: break
        await pg.wait_for_timeout(6000); await shot('2in'); print('stored',await J("localStorage.getItem('b4-maze2')"),'hash',await J("location.hash"),'say',await J("document.getElementById('say').textContent"))
        await pg.mouse.click(W/2,H/2); await pg.wait_for_timeout(500); print('lock',await J(st)); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(900); print('esc',await J(st)); await shot('3esc')
        await pg.evaluate("document.exitPointerLock()"); await pg.wait_for_timeout(900); print('unlocked',await J(st)); await shot('4un')
        print('problems',bad); await b.close()
asyncio.run(main())
