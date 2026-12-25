# the running game from its first second: what one sees in the doors, and whether anything complains. t_door.py W H dpr touch name
import asyncio,sys
from lib import *
async def main():
    port=serve(); W,H,D,T,name=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]=='1',sys.argv[5]
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e: bad.append(str(e)[:600]))
        await pg.add_init_script('window.__seed=5;window.__test=true;window.__sn=256;'); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=90000); await J("(()=>{ const a=__game.app; a.lift.first&&(a.lift.first.t=-1e9); const L=a.lift.from; L.to=0; L.k=0; })()"); await pg.wait_for_timeout(3500); print(await J("[__game.app.LK.all.map(q=>q.kind+' '+q.d.toFixed(2)),__game.app.lift.from.k,__game.G.t.toFixed(1),document.getElementById('view').getContext('webgl2').getError()]")); await pg.screenshot(path=f'shots/{name}.png',timeout=60000); print('problems',bad[:5]); await b.close()
asyncio.run(main())
