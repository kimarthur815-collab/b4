# the card game from beginning to end in real time, played with the mouse or a finger: gm.py outdir touch [win|lose|any] [secs]. he is met in the maze, his sheet is pulled off, he catches me
import asyncio,sys,time,os,random,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    out,T,how,lim=sys.argv[1],sys.argv[2]=='1',sys.argv[3] if len(sys.argv)>3 else 'any',float(sys.argv[4]) if len(sys.argv)>4 else 540; os.makedirs(out,exist_ok=True); bad=[]; V=[]; n=0; t0=time.time()
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:bad.append('[e] '+str(e)[:500])); pg.on('console',lambda m:bad.append('[c] '+m.text[:300]) if m.type in('error','warning') and '404' not in m.text and 'GPU stall' not in m.text else None); cdp=await pg.context.new_cdp_session(pg)
        async def tap(x,y):
            if T: await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]}); await asyncio.sleep(.05); await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            else: await pg.mouse.move(x,y); await asyncio.sleep(.03); await pg.mouse.click(x,y)
        async def shot(name):
            nonlocal n; n+=1; await pg.screenshot(path=f'{out}/{n:02d}_{name}.png'); a=cv2.imread(f'{out}/{n:02d}_{name}.png'); h,w=a.shape[:2]; a=cv2.resize(a,(480,round(480*h/w)),interpolation=cv2.INTER_AREA); cv2.putText(a,f'{time.time()-t1:.0f}s {name}',(6,14),0,.42,(90,255,140),1,cv2.LINE_AA); V.append(a)
        for _ in range(400):
            if await pg.evaluate("()=>{ const a=window.__game?.app; return !!(a&&a.deal?.ready&&a.cloth?.ready&&a.BO.suited); }"): break
            if _==0: await pg.evaluate("async()=>{ const g=window.__game,a=g.app; a.RUN.ring=true; if(!a.came){ await a.beings(); a.came=true; } await g.later?.(); await a.hidden(); }")
            await asyncio.sleep(.5)
        t1=time.time(); print('ready after',round(t1-t0,1)); W,H=await pg.evaluate("[innerWidth,innerHeight]")
        print(await pg.evaluate("()=>{ const g=window.__game,a=g.app,me=g.me,HU=a.HU; HU.quiet=true; for(const b of [...HU.list]) HU.gone(b,'x'); const L=a.lift?.within?.(); if(L){ const o=a.lift.world(L,0,2.2); me.x=o[0]; me.z=o[1]; } a.G.view=null; const y=me.yaw, b=HU.born('cover',me.x+Math.sin(y)*1.9,me.z-Math.cos(y)*1.9,y+Math.PI); b.called=true; b.awake=true; b.mode='stand'; b.t=0; b.tw=0; b.wait=0; b.age=5; return [a.G.hold,HU.list.length]; }")); await asyncio.sleep(1.5); await shot('covered')
        for _ in range(90):
            r=await pg.evaluate("()=>{ const a=window.__game.app; const c=a.HU.list.find(q=>q.who==='cover'&&!q.bare), me=window.__game.me; if(c){ me.ty=me.yaw=Math.atan2(c.x-me.x,-(c.z-me.z)); me.tp=me.pitch=-.1; } for(const f of a.G.more){ const o=f(); if(o?.id==='cloth'){ o.run(); return true; } } return false; }")
            if r: break
            await asyncio.sleep(.25)
        print('sheet off',r,round(time.time()-t1,1)); seen=set(); last=''; q0=time.time(); frames=[]; result=None
        ST="()=>{ const a=window.__game.app,U=a.deal,H=U.H,D=U.debug(),f=document.getElementById('floor'); return {on:U.on,T:U.T,mode:H?.mode,text:H?.text,who:H?.who,done:H?.done(),more:!!(H?.more&&H?.done()),opts:(H?.opts||[]).map(o=>[o.n,!!o.off,!!o.side,!!o.go]),turn:D.g?.turn,over:D.g?.over,a:D.g?.sides.a.team.map(f=>f.who+f.hp).join(' '),b:D.g?.sides.b.team.map(f=>f.who+f.hp).join(' '),floor:f.className+'|'+f.textContent,say:document.getElementById('say').className==='on'?document.getElementById('say').textContent:'',scene:!!a.HU.scene,hold:a.G.hold,dark:!!a.G.dark,view:a.G.view?.of||null,cloth:a.RUN.cloth,gone:JSON.stringify(a.RUN.gone||{}),grey:a.grey,pixel:a.pixel,big:document.getElementById('view').className,frames:a.time()}; }"
        started=False; ended=0
        while time.time()-t1<lim:
            s=await pg.evaluate(ST)
            if s['scene'] and 'scene' not in seen: seen.add('scene'); await shot('caught')
            fl=s['floor'].split('|')
            if fl[1] and fl[1] not in seen and 'on' in fl[0]: seen.add(fl[1]); print(f'{time.time()-t1:6.1f}s floor:',fl[1]); await shot('floor')
            if s['on'] and not started: started=True; tb=time.time(); print(f'{time.time()-t1:6.1f}s the game begins'); await pg.evaluate("h=>{ if(h==='any') return; const D=window.__game.app.deal; const id=setInterval(()=>{ const g=D.debug().g; if(!g||!D.on) return; for(const f of g.sides[h==='win'?'b':'a'].team) if(f.hp>0) f.hp=Math.min(f.hp,h==='win'?26:20); if(!D.on) clearInterval(id); },400); }",how)
            if s['on']:
                if s['text'] and s['text']!=last and s['done']: last=s['text']; print(f"{time.time()-t1:6.1f}s {s['T']:5.1f} {s['who'] or '':4s} {s['text']}")
                if s['opts']:
                    await asyncio.sleep(.35 if n>40 else .8); k=s['mode']+str(len(s['opts']))
                    L=[i for i,o in enumerate(s['opts']) if not o[1] and not o[3] and not (o[2] and random.random()<.8)] or [i for i,o in enumerate(s['opts']) if not o[1] and not o[3]]; i=random.choice(L); r=await pg.evaluate("i=>{ const b=[...document.querySelectorAll('#deal button:not(.skip)')][i]; if(!b) return null; const r=b.getBoundingClientRect(); return [r.left+r.width/2,r.top+r.height/2,b.getAttribute('aria-label')]; }",i)
                    if r:
                        await tap(r[0],r[1]); 
                        if s['mode']=='pick' and T: await asyncio.sleep(.5); await shot('pick'); await tap(r[0],r[1])
                        elif k not in seen: seen.add(k); 
                        print(f"{time.time()-t1:6.1f}s       -> {r[2]}"); await asyncio.sleep(.25)
                elif s['more']:
                    await asyncio.sleep(.5)
                    if 'more' not in seen: seen.add('more'); await shot('a touch goes on')
                    await tap(W*.4,H*.3); await asyncio.sleep(.2)
                elif s['done'] and s['turn'] and s['turn']%3==0 and ('t%d'%s['turn']) not in seen: seen.add('t%d'%s['turn']); await shot('turn%d'%s['turn'])
            elif started and not ended: ended=time.time(); print(f'{time.time()-t1:6.1f}s it is over after',round(ended-tb,1),'s;',s['a'],'/',s['b'],s['over']); result=s['over']
            if s['say'] and s['say'] not in seen: seen.add(s['say']); print(f'{time.time()-t1:6.1f}s say:',s['say'])
            if s['view'] and s['view'] not in seen: seen.add(s['view']); await asyncio.sleep(3.0); await shot('view')
            if ended and time.time()-ended>16 and not s['hold'] and not s['view']: break
            await asyncio.sleep(.06)
        s=await pg.evaluate(ST); await shot('end'); print('at the end',{k:s[k] for k in('on','hold','dark','cloth','gone','grey','pixel','big','say')}); print('problems',bad[:8])
    H_=max(v.shape[0] for v in V); C=4; V=[np.vstack([v,np.zeros((H_-v.shape[0],v.shape[1],3),np.uint8)]) for v in V]; V+=[np.zeros_like(V[0])]*(-len(V)%C); cv2.imwrite(f'{out}/sheet.jpg',np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,88])
asyncio.run(main())
