# film.py out.mp4 seconds js_setup js_each : steps the fight at 60, takes every second picture, screen and all
import asyncio,sys,time,json,subprocess,os,shutil
from playwright.async_api import async_playwright
async def main():
    out,sec,setup,each=sys.argv[1],float(sys.argv[2]),open(sys.argv[3]).read(),open(sys.argv[4]).read()
    d='/tmp/film'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=None
        for c in b.contexts:
            for q in c.pages:
                if '8101' in q.url: pg=q
        print(await pg.evaluate(setup)); await pg.evaluate("()=>{ window.__each="+each+"; const s=document.createElement('style'); s.textContent='#halt{display:none}'; document.head.append(s); }"); t=time.time(); n=int(sec*30); stop=n
        for i in range(n):
            r=await pg.evaluate("()=>{ const g=window.__game,X=g.app.box; for(let k=0;k<2;k++){ window.__each(X,g.app,g); if(X.on) X.step(1/60); } g.fix=1; window.__acc=1; g.draw(X.t); return [X.mode,X.on]; }"); await pg.screenshot(path=f'{d}/{i:05d}.jpg',type='jpeg',quality=90)
            if i%60==0: print(i,r,round(time.time()-t))
    subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',d+'/%05d.jpg','-c:v','libx264','-preset','slow','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',out]); print(out,os.path.getsize(out)//1024,'KB')
asyncio.run(main())
