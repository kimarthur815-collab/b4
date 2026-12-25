# the telephone, the menu in the middle of a call, and leaving the page: t_call.py W H name touch
import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; T=sys.argv[4]=='1'
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600]))
        await pg.add_init_script('window.__seed=48213;window.__test=true;window.__sn=64;'); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=200000); await J("__game.later()"); await pg.wait_for_function("__game.app.hands.ready===true",timeout=120000); print('ready')
        async def tap(sel):
            r=await J("(()=>{ const r=document.querySelector('%s').getBoundingClientRect(); return [r.x+r.width/2,r.y+r.height/2,r.width,r.height]; })()"%sel); print('tap',sel,[round(v) for v in r]); await (pg.touchscreen.tap(r[0],r[1]) if T else pg.mouse.click(r[0],r[1]))
        async def shot(n): await pg.screenshot(path=f'shots/{name}_{n}.png',timeout=120000)
        S="""(()=>{ const g=__game,a=g.app,o=a.phone.on; return ['t',g.G.t.toFixed(1),'on',o?o.m+' '+o.q.id+' '+o.t.toFixed(1):'-','menu',document.getElementById('menu').className,'hold',g.G.hold,'say',document.getElementById('say').textContent,'phone hidden',document.getElementById('phone').hidden].join(' | '); })()"""
        await J("(()=>{ const g=__game; g.HU.mode='off'; g.G.stirAt=g.G.echoAt=g.G.manAt=1e9; g.SND.wake(); g.G.t+=100; })()"); await pg.wait_for_function("__game.app.phone.on",timeout=60000); await pg.wait_for_timeout(1800); await shot('0ring'); print(await J(S))
        if T: await tap('#yes')
        else: await pg.keyboard.press('KeyE')
        await pg.wait_for_function("__game.app.phone.on&&__game.app.phone.on.w",timeout=30000); await pg.wait_for_timeout(2500); await shot('1talk'); print(await J(S))
        print('voice there',await J("!!__game.app.phone.on.w.wait"))
        if T: await tap('#halt')
        else: await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(1500); a=await J(S); await pg.wait_for_timeout(1500); print(a); print(await J(S)); await shot('2menu')
        await tap('#go'); await pg.wait_for_timeout(1500); print('back',await J(S))
        await J("(()=>{ Object.defineProperty(document,'hidden',{configurable:true,get:()=>true}); document.dispatchEvent(new Event('visibilitychange')); })()"); await pg.wait_for_timeout(600); print('hidden:',await J(S)); await J("(()=>{ Object.defineProperty(document,'hidden',{configurable:true,get:()=>false}); document.dispatchEvent(new Event('visibilitychange')); })()"); await pg.wait_for_timeout(600); print('visible:',await J(S)); await shot('3hidden'); await tap('#go'); await pg.wait_for_timeout(1200); print('on:',await J(S))
        await J("__game.G.t+=70"); await pg.wait_for_timeout(200); t=time.time()
        while time.time()-t<70 and await J("!!__game.app.phone.on"): await pg.wait_for_timeout(700)
        await pg.wait_for_timeout(1500); print('after the call:',await J(S)); await shot('4after'); print('problems',bad[:5]); await b.close()
asyncio.run(main())
