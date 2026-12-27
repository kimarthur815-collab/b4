# really caught, with the real game after it: t_grab.py W H name touch who
import asyncio,sys,time,json
from lib import *
async def main():
    port=serve(); W,H,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; T=sys.argv[4]=='1'; who=sys.argv[5]
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600]))
        await pg.add_init_script('window.__seed=48213;window.__test=true;window.__sn=256;'); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=200000); await J("__game.later()"); await pg.wait_for_function("__game.BO.dressed===true&&__game.app.card.ready===true",timeout=120000); await J("__game.app.hidden()"); print('all there',await J("!!__game.G.plays('%s')"%who))
        await J("""(()=>{ const g=__game,{app,me,G,HU,M}=g; HU.next=HU.rest=1e9; HU.none=true; G.stirAt=G.echoAt=G.manAt=1e9; G.hold=false; const p=app.lift.world(app.lift.from,0,2.4); me.x=p[0]; me.z=p[1]; const q=app.lift.world(app.lift.from,.3,4.4); const b=HU.born('%s',q[0],q[1],0); b.age=5; me.yaw=me.ty=Math.atan2(b.x-me.x,-(b.z-me.z)); window.__b=b; })()"""%who)
        await pg.wait_for_timeout(700); await J("(()=>{ const g=__game,b=window.__b; if(b.who==='cover'){ b.mode='stand'; g.HU.man.pull(b); b.mode='hunt'; b.t=2; b.f.on=true; } g.HU.grab(b); })()"); t=time.time(); last=''; n=0
        while time.time()-t<75:
            s=json.loads(await J("""(()=>{ const g=__game,G=g.G,app=g.app; return JSON.stringify({scene:!!g.HU.scene,dark:!!G.dark,card:document.getElementById('card')?.className,floor:document.getElementById('floor').className,film:!!app.film.on,play:app.playing?.()?1:0,box:!!app.box.on,novel:!!app.novel?.on,quit:!!G.quit}); })()""")); k=json.dumps(s)
            if k!=last: last=k; print(round(time.time()-t,2),k); await pg.wait_for_timeout(500 if s['card']!='on' else 1500); await pg.screenshot(path=f'/tmp/lay/{name}_{n}.png',timeout=120000); n+=1
            if s['quit'] and not s['dark']: break
            await pg.wait_for_timeout(50)
        print('problems',bad[:6],'shots',n); await b.close()
asyncio.run(main())
