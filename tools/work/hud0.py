# the old game screens, one after another
import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,touch,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]=='1',sys.argv[4]
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=float(sys.argv[5]) if len(sys.argv)>5 else 1,has_touch=touch,is_mobile=touch,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page()
        pg.on('console',lambda m: print('[c]',m.type,m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text else None); pg.on('pageerror',lambda e: print('[e]',str(e)[:500]))
        await pg.add_init_script('window.__seed=5;window.__still=true;'); t=time.time(); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function("window.__ready===true",timeout=280000); print('ready',round(time.time()-t,1))
        async def shot(n): await pg.screenshot(path=f'shots/{name}_{n}.png',timeout=90000)
        await pg.evaluate("document.getElementById('cover').className='off';document.getElementById('cover').style.display='none'")
        await pg.evaluate("(async()=>{const g=window.__game; g.set({x:1.2,z:3.35,yaw:1.6,ty:1.6,pitch:-.03,tp:-.03}); await g.relight(); g.draw(3); g.app.say('여긴… 지하 4층이잖아. 빨리 나가자',60);})()"); await pg.wait_for_timeout(600); await shot('hud')
        await pg.evaluate("(()=>{const g=window.__game; const b=document.getElementById('act'); b.hidden=false; b.textContent='차 밑에 숨기'; b.classList.add('thin'); document.getElementById('wind').style.setProperty('--w',.4); document.getElementById('wind').className='on';})()"); await shot('act')
        await pg.evaluate("window.__game.app.book.open()"); await pg.wait_for_timeout(300); await shot('book'); await pg.evaluate("document.getElementById('other').click()"); await pg.wait_for_timeout(200); await shot('pad'); await pg.evaluate("window.__game.app.book.close()")
        await pg.evaluate("(()=>{ const f=document.getElementById('floor'); f.innerHTML='<b>…정신을 차려 보니, 또 엘리베이터 안이야</b><p>소리를 듣고 달려왔어. 뛰지 말고, 비명이 들리면 바로 숨자.</p>'; f.className='cut on wake text'; })()"); await pg.wait_for_timeout(3500); await shot('wake')
        await pg.evaluate("document.getElementById('floor').className=''; document.getElementById('floor').innerHTML=''"); await pg.evaluate("window.__game.app.end.finish()"); await pg.wait_for_timeout(14000); await shot('end')
        await b.close()
asyncio.run(main())
