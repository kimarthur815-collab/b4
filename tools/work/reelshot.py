# reelshot.py out.jpg film W H [seconds,seconds..] : what a film looks like on the screen of the game, with the wear the game puts on it
import asyncio,sys,cv2,numpy as np
sys.path.insert(0,'/home/claude/work'); from lib import *
async def main():
    async with async_playwright() as p:
        port=serve(); b=await browser(p); W,H=int(sys.argv[3]),int(sys.argv[4]); c=await b.new_context(viewport={'width':W,'height':H},locale='ko-KR'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); await pg.add_init_script("window.__still=true;window.__seed=5;"); await pg.goto(f'http://127.0.0.1:{port}/index.html#777'); await pg.wait_for_function('window.__ready===true',timeout=280000)
        V=[]
        for f in sys.argv[2].split(','):
            await pg.evaluate("f=>{ const a=window.__game.app; window.__r=null; a.film.show(f).then(v=>window.__r=[v,a.film.last]); }",f); t0=asyncio.get_event_loop().time()
            for s in [float(v) for v in sys.argv[5].split(',')]:
                await asyncio.sleep(max(0,s-(asyncio.get_event_loop().time()-t0))); im=await pg.screenshot(type='jpeg',quality=90); V.append(cv2.imdecode(np.frombuffer(im,np.uint8),1)); print(f,s,round(asyncio.get_event_loop().time()-t0,2),await pg.evaluate("()=>[window.__game.app.film.on,document.querySelector('#reel video')?.currentTime,document.querySelector('#reel p')?.textContent]"))
            for _ in range(60):
                if await pg.evaluate("()=>window.__r"): break
                await asyncio.sleep(.3)
            print(await pg.evaluate("()=>window.__r"))
        n=len(sys.argv[5].split(',')); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+n]) for i in range(0,len(V),n)]),[1,88]); await b.close()
asyncio.run(main())
