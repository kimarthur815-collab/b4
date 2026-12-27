# profd.py url lv : where the processor's time goes along the walk of jsd.js
import asyncio,sys,json,os
from playwright.async_api import async_playwright
url,lv=sys.argv[1],int(sys.argv[2]); JS=open('/home/claude/work/live/'+os.environ.get('W','jsd.js')).read()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']); c=await b.new_context(viewport={'width':1280,'height':592}); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:300]))
        await pg.add_init_script('window.__still=true;window.__seed=48213;'); await pg.goto(url); await pg.wait_for_function('window.__ready===true',timeout=280000); o={'lv':lv,'n':300,'r':2}; print(await pg.evaluate(JS,o)); cd=await c.new_cdp_session(pg); await cd.send('Profiler.enable'); await cd.send('Profiler.setSamplingInterval',{'interval':100}); await cd.send('Profiler.start'); o['r']=6; print(await pg.evaluate(JS,o)); r=await cd.send('Profiler.stop'); await b.close()
        P=r['profile']; N={n['id']:n for n in P['nodes']}; own={}
        for s,d in zip(P['samples'],P['timeDeltas']): own[s]=own.get(s,0)+d
        par={k:n['id'] for n in P['nodes'] for k in n.get('children',[])}; name=lambda n:(n['callFrame']['functionName'] or 'anon')+' '+n['callFrame']['url'].split('/')[-1].split('?')[0]+':'+str(n['callFrame']['lineNumber']+1)+':'+str(n['callFrame']['columnNumber']); sf={}; inc={}
        for i,t in own.items():
            n=N[i]; sf[name(n)]=sf.get(name(n),0)+t; seen=set(); k=i
            while k is not None:
                m=name(N[k])
                if m not in seen: inc[m]=inc.get(m,0)+t; seen.add(m)
                k=par.get(k)
        f=1800; T=int(os.environ.get('TOP','30')); print('SELF'); [print('  %.4f %s'%(t/1000/f,n)) for n,t in sorted(sf.items(),key=lambda a:-a[1])[:T]]; print('ALL'); [print('  %.4f %s'%(t/1000/f,n)) for n,t in sorted(inc.items(),key=lambda a:-a[1])[:T]]
asyncio.run(main())
