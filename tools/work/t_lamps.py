# the lamps: called for the first time, for the second time. t_lamps.py W H name touch hard seed lv [yaw off]
import asyncio,sys,time,json
from lib import *
async def main():
    port=serve(); W,H,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; T=sys.argv[4]=='1'; HD=int(sys.argv[5]); SD=int(sys.argv[6]); LV=int(sys.argv[7]); OFF=float(sys.argv[8]) if len(sys.argv)>8 else 0
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600]))
        await pg.add_init_script("window.__seed=%d;window.__lv=%d;window.__test=true;window.__sn=256; localStorage.setItem('b4-set',JSON.stringify({hard:%d,sens:5,shake:1}));"%(SD,LV,HD)); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=200000)
        async def shot(n): await pg.screenshot(path=f'/tmp/lay/{name}_{n}.png',timeout=120000)
        await J("""off=>{ const g=__game,{app,G,HU,me,M}=g; HU.next=HU.rest=1e9; HU.none=true; G.stirAt=G.echoAt=G.manAt=1e9; G.hold=false; const L=app.lift.from; app.lift.doors(); const p=app.lift.world(L,0,2.0); }""" if False else "(()=>{ const g=__game,{app,G,HU,me}=g; HU.next=HU.rest=1e9; HU.none=true; G.stirAt=G.echoAt=G.manAt=1e9; app.lift.doors(); })()")
        await pg.wait_for_timeout(4500)
        print(await J("""(()=>{ const g=__game,{app,G,me}=g, L=app.lift.from, p=app.lift.world(L,0,1.9); Object.assign(me,{x:p[0],z:p[1]}); me.yaw=me.ty=me.yaw+%f; me.tp=me.pitch=-.02; return JSON.stringify({hard:app.hard.id,yaw:+me.yaw.toFixed(2),x:+me.x.toFixed(1),z:+me.z.toFixed(1),at:app.lift.at&&[app.lift.at.i,app.lift.at.j,app.lift.at.steps]}); })()"""%OFF)); await pg.wait_for_timeout(600)
        S="""(()=>{ const g=__game,{app,G,me}=g,o=app.guide.on; return JSON.stringify([+G.t.toFixed(2),'yaw',+me.yaw.toFixed(2),'ty',+me.ty.toFixed(2),'pitch',+me.pitch.toFixed(2),'lamps',o?o.P.length:0,'t',o?+o.t.toFixed(2):null,'life',o?+o.life.toFixed(1):null,'boards',o?o.S.length:0,'lit',o?o.P.filter(p=>p.b>0).length:0,'say',document.getElementById('say').className?document.getElementById('say').textContent:'']); })()"""
        for run in (1,2):
            await shot(f'{run}_a'); await J("(()=>{ __game.G.next=0; __game.G.key(); window.__t0=__game.G.t; })()"); last=0
            for k in range(200):
                t=await J("__game.G.t-window.__t0"); 
                if t>=last: print(run,round(t,2),await J(S)); last+= .3 if t<1.6 else 1.0; await shot(f"{run}_{'%04.1f'%t}")
                if t>(16 if run==1 else 6): break
                await pg.wait_for_timeout(30)
            if run==1: await J("(()=>{ const g=__game; g.me.ty+=2.0; })()"); await pg.wait_for_timeout(900)
        print('problems',bad[:6]); await b.close()
asyncio.run(main())
