import asyncio,sys
from lib import *
async def main():
    port=serve(); W,H,D,name=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; T=sys.argv[5]=='1'; frag=sys.argv[6] if len(sys.argv)>6 else ''
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600])); await pg.add_init_script("window.__test=true;window.__sn=64;navigator.share=async o=>{ window.__sent=o; };"+("" if frag else "window.__seed=48213;")); await pg.goto(f'http://127.0.0.1:{port}/index.html'+frag); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=200000); print('which:',await J("document.getElementById('which').textContent")); await J("(()=>{ const {app}=__game; app.RUN.t=754; app.RUN.n=2; app.RUN.lv=3; app.end.ready(); app.end.finish(); })()"); await pg.wait_for_timeout(13500); await pg.screenshot(path=f'shots/{name}.png',timeout=120000); await (pg.tap('#tell') if T else pg.click('#tell')); await pg.wait_for_timeout(300); print('sent:',await J("JSON.stringify(window.__sent)")); print('best',await J("localStorage.getItem('b4-best')"),'over?',await J("(()=>{ const a=document.getElementById('lines').getBoundingClientRect(),b=document.getElementById('ends').getBoundingClientRect(); return [Math.round(a.bottom),Math.round(b.top),Math.round(b.bottom),innerHeight]; })()")); print('problems',bad); await b.close()
asyncio.run(main())
