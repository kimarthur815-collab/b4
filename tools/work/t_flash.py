# the car that blinks by itself, in the running game: t_flash.py W H dpr touch name x z yaw
import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,D,T,name=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]=='1',sys.argv[5]; X,Z,Y=sys.argv[6:9]
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e: bad.append(str(e)[:600]))
        await pg.add_init_script('window.__seed=5;window.__test=true;window.__sn=256;'); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=200000); await J("__game.later()"); await pg.wait_for_function("__game.BO.mine===true",timeout=120000); await pg.wait_for_timeout(1500)
        await J(f"(()=>{{ const g=__game,{{app,G,HU}}=g; localStorage.removeItem('b4-head'); HU.mode='off'; HU.next=1e9; G.stirAt=G.echoAt=G.manAt=1e9; G.ask=0; g.set({{x:{X},z:{Z},yaw:{Y},ty:{Y},pitch:0,tp:0,vx:0,vz:0}}); }})()"); await pg.wait_for_timeout(2500)
        print('start',await J("__game.app.flash.start()")); t=time.time(); done=set(); L=[]
        while time.time()-t<90:
            await pg.wait_for_timeout(50); s=await J("(()=>{ const g=__game,a=g.app,o=a.flash.on; return [o?o.n:null,o?o.lit:0,o?+o.t.toFixed(1):0,+(a.sag??1).toFixed(2),+g.car.flash.toFixed(1),document.getElementById('say').className+':'+document.getElementById('say').textContent,a.hush]; })()")
            if s[0] is None: break
            k=f"{s[0]}{'on' if s[1] else 'off'}"
            if k not in done: done.add(k); L.append(k+' t'+str(s[2])+' sag'+str(s[3])+' f'+str(s[4])+' '+s[5])
            if k in('3on','6on','8on') and 's'+k not in done: done.add('s'+k); await pg.screenshot(path=f'shots/{name}_{k}.png',timeout=120000)
        print('\n'.join(L)); await pg.wait_for_timeout(2500); print('after',await J("[__game.app.sag,__game.car.busy||false,document.getElementById('say').textContent,__game.app.flash.log.map(l=>l.join(' '))]")); await pg.screenshot(path=f'shots/{name}_after.png',timeout=120000); print('problems',bad[:6]); await b.close()
asyncio.run(main())
