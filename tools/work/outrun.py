# the last floor as it really runs: a finger holds the button, the shutter goes up, out into the morning. outrun.py name [k at the start] [touch]
import asyncio,sys
from lib import *
async def main():
    port=serve(); name=sys.argv[1]; k0=float(sys.argv[2]) if len(sys.argv)>2 else .7; T=(sys.argv[3] if len(sys.argv)>3 else '1')=='1'
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':780,'height':360},device_scale_factor=1,has_touch=T,is_mobile=T,locale='ko-KR'); pg=await c.new_page(); bad=[]
        pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600])); await pg.add_init_script("window.__test=true;window.__sn=64;window.__seed=48213;window.__lv=3;"); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=200000); print('at',await J("""(()=>{ const g=__game,{app,G,me,M,HU}=g,X=app.exit,L=X.at; app.book?.start?.(); document.getElementById('go')?.click(); HU.mode='off'; if(!L) return 'no shutter'; return [L.i,L.j,app.RUN.lv]; })()""")); await pg.wait_for_timeout(5000)
        print(await J("(()=>{ const g=__game,{app,G,me,M,HU}=g,X=app.exit,L=X.at,q=app.lift.world(L,1.35,1.2); HU.clear(); Object.assign(me,{x:q[0],z:q[1],vx:0,vz:0}); me.yaw=me.ty=Math.atan2(-L.n,L.c); me.pitch=me.tp=-.2; X.k="+str(k0)+"; return [G.hold,G.read,app.on]; })()")); await pg.wait_for_timeout(2500)
        box=await J("(()=>{ const a=document.getElementById('act'),r=a.getBoundingClientRect(); return [a.hidden,a.textContent,r.x+r.width/2,r.y+r.height/2,a.className]; })()"); print('button',box); await pg.screenshot(path=f'shots/{name}0.jpg',type='jpeg',quality=85)
        if T: cd=await c.new_cdp_session(pg); await cd.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':box[2],'y':box[3]}]})
        else: await pg.keyboard.down('KeyE')
        for n in range(60):
            await pg.wait_for_timeout(700); k=await J("[__game.app.exit.k,__game.app.exit.hold,document.getElementById('say').textContent]")
            if n in(1,4): await pg.screenshot(path=f'shots/{name}{1 if n==1 else 2}.jpg',type='jpeg',quality=85); print(k)
            if k[0]>=1: break
        if T: await cd.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        else: await pg.keyboard.up('KeyE')
        print('open',k); await J("(()=>{ const g=__game,{app,me}=g,L=app.exit.at,q=app.lift.world(L,-.4,2.2); Object.assign(me,{x:q[0],z:q[1]}); me.yaw=me.ty=Math.atan2(-L.n,L.c); me.pitch=me.tp=0; })()"); await pg.wait_for_timeout(1500); await pg.screenshot(path=f'shots/{name}3.jpg',type='jpeg',quality=85)
        await J("(()=>{ const app=__game.app; app.stick.y=-1; app.stick.on=true; })()"); t=0
        for n,w in enumerate((900,900,900,900,1200,2500,3500,5000)):
            await pg.wait_for_timeout(w); t+=w; print(t,await J("[__game.app.exit.still(),document.getElementById('floor').className,document.getElementById('end').hidden,document.getElementById('end').className,__game.app.exit.log.slice(-2).map(l=>l.join(' '))]")); await pg.screenshot(path=f'shots/{name}{4+n}.jpg',type='jpeg',quality=85,timeout=120000)
        print('problems',bad); await b.close()
asyncio.run(main())
