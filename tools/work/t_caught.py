# caught in the running game, black, awake again: t_caught.py W H name touch who [menu]
import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; T=sys.argv[4]=='1'; who=sys.argv[5]
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600]))
        await pg.add_init_script('window.__seed=48213;window.__test=true;window.__sn=256;'); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=200000); await J("__game.later()"); await pg.wait_for_function("__game.BO.dressed===true&&__game.BO.suited===true",timeout=120000); print('dressed')
        async def shot(n): await pg.screenshot(path=f'shots/{name}_{n}.png',timeout=120000)
        S="""(()=>{ const g=__game,G=g.G,app=g.app; return [G.t.toFixed(1),'hold',G.hold,'dark',!!G.dark,'scene',g.HU.scene?g.HU.scene.t.toFixed(2):'-','class',document.body.className,'floor',document.getElementById('floor').className,'n',app.RUN.n,'list',g.HU.list.length,'doors',app.lift.from?app.lift.from.k.toFixed(2):'-','say',document.getElementById('say').className+':'+document.getElementById('say').textContent,'bake',g.bake.left()].join(' '); })()"""
        print(await J("""(()=>{ const g=__game,{app,me,G,HU,M}=g; HU.next=HU.rest=1e9; G.stirAt=G.echoAt=G.manAt=1e9; G.hold=false; const net=HU.net,F=HU.player(); const p=net.pick(F,5,12,(x,z)=>M.sees([me.x,1.5,me.z],[x,1.5,z],20)?Math.random():9)||[me.x,me.z+3]; const b=HU.born('%s',p[0],p[1],0); b.age=5; if('%s'==='cover'){ me.x=p[0]+1.6; me.z=p[1]; } me.yaw=me.ty=Math.atan2(b.x-me.x,-(b.z-me.z)); return [p[0].toFixed(1),p[1].toFixed(1)]; })()"""%(who,who)))
        await pg.wait_for_timeout(1500); await shot('0'); print(await J(S))
        await J("(()=>{ const g=__game,b=g.HU.list[0]; if(b.who==='cover'){ b.mode='stand'; g.HU.man.pull(b); b.mode='hunt'; b.t=2; b.f.on=true; } g.HU.grab(b); })()"); t=time.time(); done=set()
        while time.time()-t<90:
            s=await J("[__game.HU.scene?__game.HU.scene.t:-1,__game.G.hold,!!__game.G.dark,document.getElementById('floor').className]"); 
            if s[0]>.45 and 'a' not in done: await shot('1scene'); done.add('a'); print(await J(S))
            if s[2] and 'b' not in done: await shot('2dark'); done.add('b'); print(await J(S))
            if 'text' in s[3] and 'c' not in done: await pg.wait_for_timeout(900); await shot('3wake'); done.add('c'); print(await J(S))
            if 'c' in done and not s[2] and 'd' not in done: await pg.wait_for_timeout(300); await shot('4doors'); done.add('d'); print(await J(S))
            if not s[1]: break
            await pg.wait_for_timeout(60)
        await pg.wait_for_timeout(5000); await shot('5back'); print(await J(S)); print('problems',bad[:6]); await b.close()
asyncio.run(main())
