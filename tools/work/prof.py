# prof.py url lv seconds out.json [touch] : what the processor does while somebody walks about, with a very small picture so that the drawing does not get in the way
import asyncio,sys,json,time,os
from playwright.async_api import async_playwright
url,lv,sec,out=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; T=len(sys.argv)>5 and sys.argv[5]=='touch'
BOT='''()=>{ const g=window.__game,{app,me,M,G,HU}=g; let t=0; window.__frames=0; window.__t0=performance.now(); let yaw=me.yaw; const turn=()=>{ let b=null; for(let k=0;k<12;k++){ const a=k/12*6.283, h=M.cast([me.x,1.4,me.z],[Math.sin(a),0,-Math.cos(a)],20,4), d=(h?h.t:20)-(Math.cos(a-yaw)<-.4?9:0)+Math.random()*3; if(!b||d>b[0]) b=[d,a]; } yaw=b[1]; }; const f=()=>{ window.__frames++; const n=performance.now(); if(n-t>900){ t=n; turn(); } app.keys.KeyW=true; app.stick.y=-1; me.ty=yaw; if(!window.__stop) requestAnimationFrame(f); }; f(); }'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows']); c=await b.new_context(viewport={'width':240,'height':112} if not T else {'width':240,'height':112},device_scale_factor=1,has_touch=T,is_mobile=T); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:300]))
        await pg.bring_to_front(); await pg.add_init_script(f'window.__seed=48213;window.__test=true;window.__lv={lv};'+os.environ.get('EXTRA','')); await pg.goto(url); await pg.wait_for_function('window.__ready===true',timeout=280000); await pg.evaluate('async()=>{ const g=window.__game; if(!g.BO.dressed) await g.later?.(); }'); await asyncio.sleep(4)
        if os.environ.get('NODRAW','1')=='1': await pg.evaluate("()=>{ const gl=window.__game.app.gl, no=()=>{}; for(const k of ['drawElementsInstanced','drawArrays','drawArraysInstanced','drawElements','generateMipmap','blitFramebuffer','clear','readPixels']) gl[k]=no; window.__nomd=1; }")
        if os.environ.get('JS'): print(await pg.evaluate(os.environ['JS']))
        await pg.bring_to_front(); await pg.evaluate(BOT); await asyncio.sleep(3); cd=await c.new_cdp_session(pg); await cd.send('Profiler.enable'); await cd.send('Profiler.setSamplingInterval',{'interval':200}); await pg.evaluate('()=>{ window.__frames=0; window.__t0=performance.now(); }'); await cd.send('Profiler.start'); await asyncio.sleep(sec); r=await cd.send('Profiler.stop'); fr=await pg.evaluate('()=>[window.__frames,performance.now()-window.__t0,window.__game.app.me.x,window.__game.app.me.z]'); await b.close()
        P=r['profile']; json.dump({'p':P,'fr':fr},open(out,'w')); N={n['id']:n for n in P['nodes']}; dt=P['timeDeltas']; own={}; 
        for s,d in zip(P['samples'],dt): own[s]=own.get(s,0)+d
        par={}; 
        for n in P['nodes']:
            for k in n.get('children',[]): par[k]=n['id']
        name=lambda n:(n['callFrame']['functionName'] or 'anon')+' '+n['callFrame']['url'].split('/')[-1].split('?')[0]+':'+str(n['callFrame']['lineNumber']+1)+':'+str(n['callFrame']['columnNumber'])
        selft={}; inc={}
        for i,t in own.items():
            n=N[i]; selft[name(n)]=selft.get(name(n),0)+t; seen=set(); k=i
            while k is not None:
                m=name(N[k])
                if m not in seen: inc[m]=inc.get(m,0)+t; seen.add(m)
                k=par.get(k)
        f=fr[0]; print('frames',f,'in',round(fr[1]/1000,1),'s at',[round(v,1) for v in fr[2:]]); skip=('(idle)','(program)'); tot=sum(t for n,t in selft.items() if not n.startswith(skip)); print('script per picture',round(tot/1000/f,2),'ms, of it garbage',round(selft.get('(garbage collector) :0:-1',0)/1000/f,3))
        print('SELF'); [print('  %.3f %s'%(t/1000/f,n)) for n,t in sorted(selft.items(),key=lambda a:-a[1])[:int(os.environ.get('TOP','38'))]]
        print('WITH ALL INSIDE'); [print('  %.3f %s'%(t/1000/f,n)) for n,t in sorted(inc.items(),key=lambda a:-a[1])[:int(os.environ.get('TOP','38'))+12]]
asyncio.run(main())
