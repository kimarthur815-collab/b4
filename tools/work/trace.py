# trace.py url lv seconds [touch] : what the browser itself does in every picture beside the script: style, layout, painting, putting layers together
import asyncio,sys,json,os
from playwright.async_api import async_playwright
url,lv,sec=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); T=len(sys.argv)>4 and sys.argv[4]=='touch'
src=open('/home/claude/work/prof.py').read(); BOT=src.split("BOT='''")[1].split("'''")[0]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows']); c=await b.new_context(viewport={'width':844,'height':390},device_scale_factor=1,has_touch=T,is_mobile=T); pg=await c.new_page()
        await pg.add_init_script(f'window.__seed=48213;window.__test=true;window.__lv={lv};'); await pg.goto(url); await pg.wait_for_function('window.__ready===true',timeout=280000); await pg.evaluate('async()=>{ const g=window.__game; if(!g.BO.dressed) await g.later?.(); }'); await asyncio.sleep(3)
        await pg.evaluate("()=>{ const gl=window.__game.app.gl, no=()=>{}; for(const k of ['drawElementsInstanced','drawArrays','drawArraysInstanced','drawElements','generateMipmap','blitFramebuffer','clear','readPixels']) gl[k]=no; window.__nomd=1; }")
        await pg.evaluate(BOT); await asyncio.sleep(3); cd=await b.new_browser_cdp_session(); ev=[]; done=asyncio.Event(); cd.on('Tracing.dataCollected',lambda e: ev.extend(e['value'])); cd.on('Tracing.tracingComplete',lambda e: done.set()); await pg.evaluate('()=>{ window.__frames=0; }')
        await cd.send('Tracing.start',{'categories':'devtools.timeline,disabled-by-default-devtools.timeline,blink,cc','transferMode':'ReportEvents'}); await asyncio.sleep(sec); fr=await pg.evaluate('()=>window.__frames'); await cd.send('Tracing.end'); await done.wait(); await b.close()
        by={}; n={}
        for e in ev:
            if e.get('ph')=='X': k=e['name']; by[k]=by.get(k,0)+e.get('dur',0)/1000; n[k]=n.get(k,0)+1
        print('pictures',fr); [print('  %.3f ms  x%.2f  %s'%(t/fr,n[k]/fr,k)) for k,t in sorted(by.items(),key=lambda a:-a[1])[:45]]
asyncio.run(main())
