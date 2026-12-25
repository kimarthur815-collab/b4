# presses through the game like a person with a phone: t_flow.py W H name [touch=1] [pre]
import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; T=(sys.argv[4] if len(sys.argv)>4 else '1')=='1'
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600]))
        await pg.add_init_script('window.__seed=48213;'+(sys.argv[5] if len(sys.argv)>5 else '')); t=time.time(); await pg.goto(f'http://127.0.0.1:{port}/index.html')
        J=lambda s: pg.evaluate(s)
        async def shot(n): await pg.screenshot(path=f'shots/{name}_{n}.png',timeout=120000)
        async def tap(sel): await (pg.tap(sel,timeout=60000) if T else pg.click(sel,timeout=60000))
        await pg.wait_for_function("document.getElementById('menu').classList.contains('on')",timeout=60000); print('menu after',round(time.time()-t,1),await J("document.getElementById('go').innerText.replace(/\\n/g,' ')"))
        await tap('#go'); print('pressed early:',await J("[document.getElementById('go').className,document.getElementById('go').innerText.replace(/\\n/g,' '),!!document.fullscreenElement].join(' | ')")); await pg.wait_for_timeout(600); await shot('0early')
        for k in range(12):
            await pg.wait_for_timeout(1500); s=await J("[document.getElementById('go').innerText.replace(/\\n/g,' '),document.getElementById('menu').className,document.getElementById('front').className,document.getElementById('front').hidden].join(' | ')"); print(round(time.time()-t,1),s)
            if 'off' in s: break
        await shot('1in'); await pg.wait_for_timeout(5000); await shot('2open'); print('say:',await J("document.getElementById('say').textContent"),'menu',await J("document.getElementById('menu').className+' '+getComputedStyle(document.getElementById('menu')).visibility"))
        await tap('#halt'); await pg.wait_for_timeout(700); await shot('3halt'); print('halt:',await J("[document.getElementById('menu').className,document.body.className,document.getElementById('here').innerText.replace(/\\n/g,' ')].join(' | ')"))
        await tap('[data-id=help]'); await pg.wait_for_timeout(400); await shot('4keys'); await tap('[data-id=num]'); await tap('#other'); await pg.wait_for_timeout(300)
        for d in '777': await pg.evaluate(f"[...document.querySelectorAll('#digits button')].find(b=>b.textContent==='{d}').click()")
        await pg.wait_for_timeout(300); await shot('5pad'); print('typed',await J("document.getElementById('typed').textContent+' '+document.getElementById('goto').disabled"))
        await tap('#go'); await pg.wait_for_timeout(500); print('back:',await J("[document.getElementById('menu').className,document.body.className].join(' | ')"))
        await tap('#key'); await pg.wait_for_timeout(700); await shot('6key'); print('key',await J("document.getElementById('key').className"))
        await tap('#lamp'); await pg.wait_for_timeout(1500); await shot('7lamp'); print('lamp',await J("document.getElementById('lamp').getAttribute('aria-pressed')"))
        print('storage',await J("JSON.stringify(Object.fromEntries(Object.entries(localStorage)))")); print('problems',bad); await b.close()
asyncio.run(main())
