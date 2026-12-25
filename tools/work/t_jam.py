# the doors in the running game: t_jam.py W H name touch
import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; T=sys.argv[4]=='1'
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600]))
        await pg.add_init_script('window.__seed=48213;window.__test=true;window.__sn=256;'); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=200000); await J("__game.later()"); await pg.wait_for_function("__game.BO.dressed===true",timeout=120000); print('dressed')
        async def shot(n): await pg.screenshot(path=f'shots/{name}_{n}.png',timeout=120000)
        print(await J("""(()=>{ const g=__game,{app,me,G,HU}=g,U=app.lift; HU.next=HU.rest=1e9; G.stirAt=G.echoAt=G.manAt=1e9; G.hold=false; U.moves=0; const L=U.at; if(!L) return 'none '+U.log.map(l=>l.join(' ')).join(' / '); const p=U.world(L,0,.9); me.x=p[0]; me.z=p[1]; me.yaw=me.ty=Math.atan2(-L.n,L.c); app.RUN.rides=0; return [L.i,L.j,L.gap,L.to]; })()""")); await pg.wait_for_timeout(2500)
        print(await J("""(()=>{ const g=__game,{app,me}=g,U=app.lift,L=U.at; if(!L) return 'gone '+U.log.map(l=>l.join(' ')).join(' / '); const p=U.world(L,0,-1.0); me.x=p[0]; me.z=p[1]; me.vx=me.vz=0; me.yaw=me.ty=Math.atan2(L.n,-L.c); return [L.i,L.j,L.gap,L.to]; })()"""))
        t=time.time()
        for k in range(40):
            await pg.wait_for_timeout(150); s=await J("[document.getElementById('act').hidden?'-':document.getElementById('act').textContent,document.getElementById('say').textContent,__game.HU.list.length].join(' | ')")
            if '문 닫기' in s and '온다' in s: break
        print(round(time.time()-t,1),s); await shot('0open')
        await pg.wait_for_timeout(int(sys.argv[5]) if len(sys.argv)>5 else 700); await (pg.tap('#act') if T else pg.keyboard.press('KeyE')); t=time.time(); n=0; shots=0
        while time.time()-t<60:
            m=await J("(__game.app.lift.ride?.m||'-')+(__game.HU.scene?' scene':'')")
            if m.startswith('jam'):
                if shots==0: await shot('1jam'); shots=1
                if T: await J("document.getElementById('act').click()")
                else: await pg.keyboard.press('KeyE')
                n+=1
                if n==5: await shot('2push')
            elif m in('up','- scene') or 'scene' in m: break
            else: await pg.wait_for_timeout(60)
        print('end',m,'presses',n,await J("__game.app.lift.log.slice(-6).map(l=>l.join(' ')).join(' / ')"),await J("document.getElementById('say').textContent")); await pg.wait_for_timeout(1500); await shot('3end'); t=time.time()
        while time.time()-t<100 and await J("!!__game.app.lift.ride"): await pg.wait_for_timeout(1000)
        print('ride over after',round(time.time()-t,1),await J("[__game.app.RUN.lv,!!__game.app.lift.ride,__game.G.t.toFixed(1),document.getElementById('say').textContent,__game.app.lift.log.slice(-8).map(l=>l.join(' ')).join(' / ')].join(' | ')")); await pg.wait_for_timeout(2500); await shot('4out'); print('problems',bad[:6]); await b.close()
asyncio.run(main())
