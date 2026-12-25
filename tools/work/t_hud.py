# what lies over the picture while playing: t_hud.py W H dpr touch name
import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,D,T,name=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]=='1',sys.argv[5]
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page()
        pg.on('console',lambda m: print('[c]',m.type,m.text[:400]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text else None); pg.on('pageerror',lambda e: print('[e]',str(e)[:900]))
        await pg.add_init_script('window.__seed=5;window.__still=true;'); t=time.time(); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function("window.__ready===true",timeout=280000); print('ready',round(time.time()-t,1)); await pg.wait_for_timeout(1200)
        async def shot(n,w=500): await pg.wait_for_timeout(w); await pg.screenshot(path=f'shots/{name}_{n}.png',timeout=90000)
        J=lambda s: pg.evaluate(s)
        await J("(async()=>{const g=window.__game; g.set({x:3.0,z:5.6,yaw:1.35,ty:1.35,pitch:.0,tp:.0}); g.app.around(0,1); await g.relight(); g.draw(3); g.app.say('여긴… 지하 4층이잖아. 빨리 나가자',60);})()"); await shot('hud')
        await J("(()=>{ const b=document.getElementById('act'); b.hidden=false; b.textContent='올라가기'; document.getElementById('wind').style.setProperty('--w',.4); document.getElementById('wind').className='on'; document.getElementById('lamp').style.setProperty('--bat',.62); document.getElementById('lamp').setAttribute('aria-pressed','true'); document.getElementById('key').classList.add('lit'); window.__game.turnTorch(true); window.__game.draw(3); window.__game.app.say('띵 소리다! 오른쪽 앞이야. 조금 멀어',60); })()"); await shot('act')
        await J("(()=>{ const b=document.getElementById('act'); b.textContent='차 밑에 숨기'; b.classList.add('thin'); document.getElementById('wind').style.setProperty('--w',.12); document.getElementById('wind').className='on out'; document.getElementById('lamp').style.setProperty('--bat',.12); document.getElementById('lamp').classList.add('weak'); document.getElementById('lamp').setAttribute('aria-pressed','false'); document.getElementById('key').classList.remove('lit'); window.__game.app.say('헉… 헉… 더는 못 뛰겠어. 조금만 걷자',60); })()"); await shot('thin')
        await J("(()=>{ document.body.classList.add('hid'); const a=document.getElementById('air'); a.hidden=false; a.style.setProperty('--air',.7); const b=document.getElementById('act'); b.textContent='나오기'; window.__game.app.say('가까이 오면 숨을 참자',60); })()"); await shot('air')
        await J("(()=>{ document.body.classList.remove('hid'); document.getElementById('air').hidden=true; document.getElementById('act').hidden=true; window.__game.app.book.mode='halt'; window.__game.G.hold=false; window.__game.app.RUN.n=2; window.__game.app.RUN.t=745; window.__game.app.book.open(); })()"); await shot('halt')
        await J("document.querySelector('[data-id=help]').click()"); await shot('halt2'); await J("document.querySelector('[data-id=num]').click()"); await shot('halt3'); await J("window.__game.app.book.close()")
        await J("(()=>{ const f=document.getElementById('floor'); f.innerHTML='<b>…정신을 차려 보니, 또 엘리베이터 안이야</b><p>소리를 듣고 달려왔어. 뛰지 말고, 비명이 들리면 바로 숨자.</p>'; f.className='cut on wake text'; })()"); await shot('wake',3500)
        await J("document.getElementById('floor').className=''; document.getElementById('floor').innerHTML=''"); await J("window.__game.app.end.finish()"); await shot('end',15000)
        await b.close()
asyncio.run(main())
