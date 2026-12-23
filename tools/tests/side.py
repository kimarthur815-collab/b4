# the page held upright, held sideways, and in a tall window on a computer: side.py out
import sys,asyncio,http.server,threading,functools,os
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.environ.get('VDIR','/home/claude/work/maze/site'))); threading.Thread(target=srv.serve_forever,daemon=True).start()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
        for n,w,h,t in (('upright',412,840,True),('sideways',840,412,True),('window',760,900,False)):
            if len(sys.argv)>2 and n not in sys.argv[2]: continue
            c=await b.new_context(viewport={'width':w,'height':h},has_touch=t,is_mobile=t,device_scale_factor=1,locale='ko-KR'); pg=await c.new_page(); bad=[]; pg.on('pageerror',lambda e: bad.append(str(e)[:300])); await pg.add_init_script('window.__test=true;window.__seed=5;'); await pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); await pg.wait_for_timeout(700); await pg.screenshot(path=f'{sys.argv[1]}_{n}_load.png'); await pg.wait_for_function("window.__ready===true",timeout=200000); await pg.wait_for_timeout(3500); await pg.screenshot(path=f'{sys.argv[1]}_{n}.png',timeout=90000)
            if t:
                await pg.tap('#fx'); await pg.wait_for_timeout(1500); await pg.screenshot(path=f'{sys.argv[1]}_{n}_panel.png',timeout=90000); cdp=await c.new_cdp_session(pg); S=(lambda x,y:(w-y,x)) if h>w else (lambda x,y:(x,y)); H=min(w,h)
                a=await pg.evaluate("(()=>{const r=document.getElementById('chips').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()"); cy=a[0]+a[2]/2 if h>w else a[1]+a[3]/2; cy=(w-cy) if h>w else cy
                async def drag(x0,y0,x1,y1,ms=300):
                    q=S(x0,y0); await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':q[0],'y':q[1],'id':1}]})
                    for k in range(1,11): q=S(x0+(x1-x0)*k/10,y0+(y1-y0)*k/10); await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':q[0],'y':q[1],'id':1}]}); await pg.wait_for_timeout(ms/10)
                    await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); await pg.wait_for_timeout(700)
                sc=lambda: pg.evaluate("[document.getElementById('chips').scrollLeft,Object.keys(window.__game.on()).filter(k=>window.__game.on()[k]).length].join()"); print(n,'row before',await sc()); await drag(500,cy,300,cy); print('after pulling 200 px',await sc()); await pg.tap('#shut'); await pg.wait_for_timeout(400)
                g=lambda: pg.evaluate("(()=>{const m=window.__game.me;return [m.ty,m.tp,m.x,m.z]})()"); a=await g(); await drag(560,200,660,200,600); q=await g(); print('100 right:',round((q[0]-a[0])*57.3,1)); a=q; await drag(560,150,560,250,600); q=await g(); print('100 down:',round((q[1]-a[1])*57.3,1))
                q=S(150,280); await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':q[0],'y':q[1],'id':1}]}); q=S(150,225); await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':q[0],'y':q[1],'id':1}]}); await pg.wait_for_timeout(1500); await pg.screenshot(path=f'{sys.argv[1]}_{n}_walk.png',timeout=90000); await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); z=await g(); print('stick up: walked',round(((z[2]-q[0] if False else z[2]-(await g())[2])),2),z[2:])
            print(n,'problems',bad); await c.close()
        await b.close()
asyncio.run(main())
