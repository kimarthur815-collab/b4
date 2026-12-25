# a saved game: go on with it, or begin anew. t_cont.py W H name touch go|again
import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; T=sys.argv[4]=='1'; what=sys.argv[5]
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600]))
        await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await J("localStorage.setItem('b4-maze2',JSON.stringify({seed:48213,lv:2,t:321,n:3,d:1}))"); await J("localStorage.setItem('b4-bat',JSON.stringify({seed:48213,b:.4}))"); await pg.reload()
        await pg.wait_for_function("document.getElementById('menu').classList.contains('on')",timeout=60000); await pg.wait_for_timeout(500); await pg.screenshot(path=f'shots/{name}_0.png'); print('title:',await J("document.getElementById('list').innerText.replace(/\\n+/g,' / ')"))
        sel='#go' if what=='go' else '#again'; await (pg.tap(sel) if T else pg.click(sel)); t=time.time()
        await pg.wait_for_function("document.getElementById('front').hidden",timeout=200000); print('in after',round(time.time()-t,1)); await pg.wait_for_timeout(6000); await pg.screenshot(path=f'shots/{name}_1.png',timeout=120000)
        print('say:',await J("document.getElementById('say').textContent"),'| saved',await J("localStorage.getItem('b4-maze2')"),'| bat',await J("localStorage.getItem('b4-bat')")); await (pg.tap('#halt') if T else pg.keyboard.press('Escape')); await pg.wait_for_timeout(1200); print('halt:',await J("document.getElementById('here').innerText.replace(/\\n/g,' ')+' | '+document.getElementById('menu').className")); await pg.screenshot(path=f'shots/{name}_2.png',timeout=120000); print('problems',bad[:5]); await b.close()
asyncio.run(main())
