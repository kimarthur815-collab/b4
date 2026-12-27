# spike.py url lv seconds : the longest stretches of script while somebody walks about with everything awake, and what was at work in them. the chip is left out
import asyncio,sys,json,os
from playwright.async_api import async_playwright
url,lv,sec=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); src=open('/home/claude/work/prof.py').read(); BOT=src.split("BOT='''")[1].split("'''")[0]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows']); c=await b.new_context(viewport={'width':240,'height':112}); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:300]))
        await pg.add_init_script(f'window.__seed=48213;window.__test=true;window.__lv={lv};'); await pg.goto(url); await pg.wait_for_function('window.__ready===true',timeout=280000); await pg.evaluate('async()=>{ const g=window.__game; if(!g.BO.dressed) await g.later?.(); }'); await asyncio.sleep(3)
        await pg.evaluate("()=>{ const g=window.__game,gl=g.app.gl, no=()=>{}; for(const k of ['drawElementsInstanced','drawArrays','drawArraysInstanced','drawElements','generateMipmap','blitFramebuffer','clear','readPixels']) gl[k]=no; window.__nomd=1; g.app.lampOn(); }"); await pg.evaluate(BOT); await asyncio.sleep(4); cd=await c.new_cdp_session(pg); await cd.send('Profiler.enable'); await cd.send('Profiler.setSamplingInterval',{'interval':150}); await pg.evaluate(os.environ.get('JS','()=>{ window.__frames=0; }')); await cd.send('Profiler.start'); await asyncio.sleep(sec); r=await cd.send('Profiler.stop'); info=await pg.evaluate('()=>[window.__frames,window.__game.G.t,window.__game.HU.list.map(b=>b.k||b.kind||b.who).join()]'); await b.close()
        P=r['profile']; N={n['id']:n for n in P['nodes']}; par={k:n['id'] for n in P['nodes'] for k in n.get('children',[])}; nm=lambda n:(n['callFrame']['functionName'] or 'anon')+' '+n['callFrame']['url'].split('/')[-1].split('?')[0]+':'+str(n['callFrame']['lineNumber']+1)+':'+str(n['callFrame']['columnNumber'])
        segs=[]; cur=None; t=0
        for s,d in zip(P['samples'],P['timeDeltas']):
            n=N[s]['callFrame']['functionName']
            if n in('(idle)',): 
                if cur: segs.append(cur); cur=None
                t+=d; continue
            if cur is None: cur={'at':t,'d':0,'S':[]}
            cur['d']+=d; cur['S'].append((s,d)); t+=d
        D=sorted([g['d']/1000 for g in segs]); q=lambda f:D[min(len(D)-1,int(len(D)*f))]; print('info',info,'stretches',len(D),'median %.2f 90%% %.2f 99%% %.2f 99.9%% %.2f most %.1f ms'%(q(.5),q(.9),q(.99),q(.999),D[-1]),'over 8 ms:',sum(1 for v in D if v>8),'over 16:',sum(1 for v in D if v>16))
        tot={}
        for g in sorted(segs,key=lambda g:-g['d'])[:int(os.environ.get('TOP','14'))]:
            inc={}
            for s,d in g['S']:
                seen=set(); k=s
                while k is not None:
                    m=nm(N[k])
                    if m not in seen: inc[m]=inc.get(m,0)+d/1000; seen.add(m)
                    k=par.get(k)
            print('  %.1f ms at %.1f s: '%(g['d']/1000,g['at']/1e6)+' | '.join('%s %.1f'%(k,v) for k,v in sorted(inc.items(),key=lambda a:-a[1]) if not k.startswith('(root)'))[:int(os.environ.get('CUT','520'))])
asyncio.run(main())
