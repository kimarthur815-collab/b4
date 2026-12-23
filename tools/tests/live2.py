# the real loop with fingers, all new buttons: live2.py out
import sys,asyncio,http.server,threading,functools,os,time,json
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
D=os.environ.get('VDIR','/home/claude/work/maze/site'); srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D)); threading.Thread(target=srv.serve_forever,daemon=True).start()
async def main():
    async with async_playwright() as p:
        W,H=int(os.environ.get('VW',412)),int(os.environ.get('VH',860)); b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=float(os.environ.get('VD','1')),has_touch=True,is_mobile=True,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]; o=sys.argv[1]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:300]))
        async def shot(n):
            if not os.environ.get('NOSHOT'): await pg.screenshot(path=f'{o}_{n}.png',timeout=90000)
        await pg.add_init_script('window.__test=true;window.__seed=5;'+os.environ.get('VPRE','')); t=time.time(); await pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); await pg.wait_for_function("window.__ready===true||document.getElementById('msg').textContent.includes('못했')",timeout=200000); print('ready',round(time.time()-t,1),await pg.evaluate("document.getElementById('msg').textContent"))
        cdp=await c.new_cdp_session(pg); st=lambda: pg.evaluate("(()=>{const g=window.__game,m=g.me,s=g.stat();return JSON.stringify({x:+m.x.toFixed(2),z:+m.z.toFixed(2),yaw:+m.yaw.toFixed(2),t:+g.G.t.toFixed(1),rate:+s.rate.toFixed(1),q:s.q,scale:+s.scale.toFixed(2),left:g.bake.left(),say:document.getElementById('say').textContent,on:document.getElementById('say').className,sound:g.SND.ready})})()")
        SX=(lambda x,y:(W-y,x)) if H>W else (lambda x,y:(x,y))
        async def touch(kind,pts): await cdp.send('Input.dispatchTouchEvent',dict(type=kind,touchPoints=[dict(x=SX(x,y)[0],y=SX(x,y)[1],id=i) for i,(x,y) in pts.items()]))
        await pg.wait_for_timeout(2500); print('start',await st()); await shot('start')
        await touch('touchStart',{1:(120,300)}); await touch('touchMove',{1:(120,240)}); await pg.wait_for_timeout(1800); await touch("touchEnd",{}); print("walked",await st())
        await pg.tap('#key'); await pg.wait_for_timeout(1500); print('key',await st()); await shot('key')
        # stand in front of a wall and draw
        await pg.evaluate("(()=>{const g=window.__game,M=g.M; let best=null; for(let a=0;a<64;a++){const y=a/64*6.283,h=M.cast([g.me.x,1.5,g.me.z],[Math.sin(y),0,-Math.cos(y)],26,12); if(h&&h.k==='w'&&!(h.o&&h.j===0&&h.i>=-2&&h.i<=1)&&h.t>1.6&&(!best||h.t<best[0])) best=[h.t,y];} const [t,y]=best,k=Math.max(0,t-1.9); g.set({x:g.me.x+Math.sin(y)*k,z:g.me.z-Math.cos(y)*k,yaw:y,ty:y,pitch:-.02,tp:-.02}); })()"); await pg.wait_for_timeout(3500); await pg.tap('#chalk'); await pg.wait_for_timeout(900); print('chalk',await st())
        S=[[(345,310),(365,250),(385,180),(405,110),(430,180),(455,250),(475,310)],[(375,235),(410,240),(445,235)]]
        for s in S:
            await touch('touchStart',{5:s[0]})
            for a,bb in zip(s,s[1:]):
                for k in range(1,6): await touch('touchMove',{5:(a[0]+(bb[0]-a[0])*k/5,a[1]+(bb[1]-a[1])*k/5)}); await pg.wait_for_timeout(25)
            await touch('touchEnd',{}); await pg.wait_for_timeout(200)
        await pg.wait_for_timeout(1500); await shot('draw'); print('marks',await pg.evaluate("JSON.stringify(window.__game.MK.list().map(m=>[m.k,m.i,m.j,m.s]))+' strokes '+window.__game.MK.pics().map(p=>p.st.length+':'+p.st.map(s=>s.length)).join()"))
        await pg.tap('#done'); await pg.wait_for_timeout(1200); await shot('done'); await pg.tap('#lamp'); await pg.wait_for_timeout(1500); await shot('torch'); await pg.tap('#lamp')
        await pg.tap('#mute'); await pg.wait_for_timeout(300); print('mute',await pg.evaluate("document.getElementById('mute').getAttribute('aria-label')+' '+localStorage.getItem('b4-sound')")); await pg.tap('#mute')
        await pg.tap('#fx'); await pg.wait_for_timeout(1500); await shot('panel'); await pg.tap('#styles button:nth-child(4)'); await pg.wait_for_timeout(1500); await shot('tape'); await pg.tap('#styles button:nth-child(4)'); await pg.tap('#shut')
        # next to the car
        await pg.evaluate("(()=>{const g=window.__game,C=g.M.CAR; g.G.moves=0; for(let k=0;k<64;k++){const a=k/64*6.283,x=C.x+Math.sin(a)*2.8,z=C.z-Math.cos(a)*2.8; if(g.M.free(x-.3,z-.3,x+.3,z+.3)&&g.M.sees([x,1.5,z],[C.x,1,C.z])){ const y=Math.atan2(C.x-x,-(C.z-z)); g.set({x,z,yaw:y,ty:y,pitch:-.15,tp:-.15}); break; } } })()"); await pg.wait_for_timeout(5000); print('car',await st(),await pg.evaluate("document.getElementById('act').hidden+' '+window.__game.G.carD().toFixed(2)")); await shot('car')
        if not await pg.evaluate("document.getElementById('act').hidden"): await pg.tap('#act')
        await pg.wait_for_timeout(5200); await shot('ride'); await pg.wait_for_function("window.__game.G.hold===false",timeout=120000); await pg.wait_for_timeout(2500); print('next floor',await st(),await pg.evaluate("window.__game.M.level()+' '+localStorage.getItem('b4-maze2')")); await shot('b5')
        print('log',await pg.evaluate("JSON.stringify(window.__game.G.log.slice(-14))")); print('problems',bad); await b.close()
asyncio.run(main())
