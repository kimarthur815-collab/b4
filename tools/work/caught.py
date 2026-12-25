# caught in the hidden maze: what follows, in real time. caught.py out.jpg who touch answers cols [again]
import asyncio,sys,time,cv2,numpy as np
from playwright.async_api import async_playwright
async def main():
    out,who,T,plan,C=sys.argv[1],sys.argv[2],sys.argv[3]=='1',[int(c)-1 for c in sys.argv[4]],int(sys.argv[5]); V=[]; bad=[]; t0=time.time()
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:bad.append('[e] '+str(e)[:400])); pg.on('console',lambda m:bad.append('[c] '+m.text[:300]) if m.type in('error','warning') and '404' not in m.text and 'GPU stall' not in m.text else None)
        W,H=await pg.evaluate("[innerWidth,innerHeight]"); up=H>W; cdp=await pg.context.new_cdp_session(pg)
        async def finger(x,y): await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]}); await asyncio.sleep(.06); await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        async def shot(n): d=await pg.screenshot(type='jpeg',quality=90); a=cv2.imdecode(np.frombuffer(d,np.uint8),1); cv2.putText(a,f'{time.time()-t1:.1f}s {n[:14]}' if n.isascii() else f'{time.time()-t1:.1f}s',(8,16),0,.45,(120,255,160),1,cv2.LINE_AA); V.append(a)
        async def hit(sel,k=0):
            q=await pg.evaluate("([s,k])=>{ const b=document.querySelectorAll(s)[k]; if(!b) return null; const r=b.getBoundingClientRect(); return [r.left+r.width/2,r.top+r.height/2]; }",[sel,k]); 
            if q: await (finger(*q) if T else pg.mouse.click(*q))
            return bool(q)
        ST="()=>{ const a=window.__game.app, n=document.querySelector('#novel'), f=document.getElementById('floor'); return {hold:a.G.hold,read:a.G.read,dark:!!a.G.dark,rest:!!a.snd.rest,body:document.body.className,floor:f.className+'|'+f.textContent,say:document.getElementById('say').className==='on'?document.getElementById('say').textContent:'',scene:!!a.HU.scene,n:n&&[n.className,n.querySelector('.say').textContent,!!n.querySelector('.more.on'),!!n.querySelector('.pick.on button')],lift:!!a.lift.within?.(),gone:JSON.stringify(a.RUN.gone||{}),who:a.HU.list.map(b=>b.who).join('+'),ring:!!a.RUN.ring,got:[a.RUN.mitt,a.RUN.head,a.RUN.beam,a.RUN.tool,a.RUN.note]}; }"
        for _ in range(200):
            if await pg.evaluate("w=>{ const a=window.__game?.app; return !!(a&&a.book.mode!=='first'&&!a.G.hold&&(w!=='woman'?a.beat?.ready:a.novel?.ready)); }",who): break
            await asyncio.sleep(.5)
        print('ready after',round(time.time()-t0,1)); t1=time.time()
        # she comes near, and touches
        print('caught',await pg.evaluate("w=>{ const a=window.__game.app, me=window.__game.me, HU=a.HU; HU.safe=false; HU.tame=false; HU.none=false; if(w!=='woman') a.film.has=()=>false; for(const b of [...HU.list]) HU.gone(b,'x'); const L=a.lift?.within?.(); if(L){ const o=a.lift.world(L,0,1.9); me.x=o[0]; me.z=o[1]; } const y=me.yaw,b=HU.born(w,me.x+Math.sin(y)*1.3,me.z-Math.cos(y)*1.3,y+Math.PI); b.age=3; HU.grab(b); return [!!HU.scene,HU.scene?.b.who]; }",who)); last=''; texts=[]; end=0; prev=None
        while time.time()-t1<260:
            s=await pg.evaluate(ST); n=s['n']; now=(s['floor'],s['say'])
            if now!=prev and (s['floor'].split('|')[1] or s['say']): texts.append((round(time.time()-t1,1),s['floor'] if s['floor'].split('|')[1] and 'on' in s['floor'].split('|')[0] else 'say: '+s['say'])); await asyncio.sleep(.5); await shot('t'); 
            prev=now
            if n:
                if n[3]: await asyncio.sleep(.5); await shot('ask'); await hit('#novel .pick button',plan.pop(0)); await asyncio.sleep(.9); continue
                if n[2] and n[1]!=last and 'asks' not in n[0] and 'talks' in n[0]:
                    await asyncio.sleep(.55); s2=await pg.evaluate(ST)
                    if s2['n'] and s2['n'][3]: continue
                    last=n[1]; texts.append((round(time.time()-t1,1),n[1])); await shot('l'); await ((finger(W*.5,H*.86) if not up else finger(W*.14,H*.5)) if T else pg.mouse.click(W*.5,H*.86)); continue
            elif who!='woman' and s['say'] and not s['dark'] and time.time()-t1>6 and len([x for x in texts if x[1].startswith('say')])>=3: break
            if who=='woman' and texts and not n and not s['hold'] and time.time()-t1>8:
                end=end or time.time()
                if time.time()-end>4: break
            await asyncio.sleep(.05)
        for x in texts: print('  ',*x)
        s=await pg.evaluate(ST); s.pop('n'); print('at the end',s); await shot('end'); print('problems',bad[:6])
    h,w=V[0].shape[:2]; s=(2400//C)/w; V=[cv2.resize(a,(2400//C,round(h*s)),interpolation=cv2.INTER_AREA) for a in V]; V+=[np.zeros_like(V[0])]*(-len(V)%C); cv2.imwrite(out,np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,86])
asyncio.run(main())
