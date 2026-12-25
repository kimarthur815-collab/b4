# the whole way in real time: caught by the tall one, his three rounds, won or lost, back in the maze. stlive.py out.jpg win|step|turn|run [w h touch lv]
import asyncio,sys,time,cv2,numpy as np
sys.path.insert(0,'/home/claude/work'); from lib import *
BOT="""how=>{ const a=window.__game.app,U=a.statues,K=a.keys,me=a.me; let at=0,last='',syl=0,n=0; window.__sh=[]; const flag=k=>window.__sh.push(k); window.__bot=setInterval(()=>{ if(!U.on){ K.KeyW=K.ShiftLeft=false; return; } const t=U.T,m=U.m; if(m!==last){ if(m==='hark'||m==='look'&&last!=='hark') at=t; if(m==='line'){ syl=t; n=0; } flag(m+(U.round+1)); last=m; } if(U.n!==n){ n=U.n; syl=t; if(n===6&&U.round===2) flag('dark'); } let w=m==='line'?U.n<8&&!(t-syl>.55&&U.n>0):m==='back'; const r=U.round; if(how==='step'&&r===1&&m==='look') w=true; if(how==='turn'&&r===2&&m==='stare'&&U.stare>1.6) me.ty+=.02; if(how==='run'&&m==='line'){ K.ShiftLeft=true; } else K.ShiftLeft=false; K.KeyW=w; },16); }"""
async def main():
    out,how=sys.argv[1],sys.argv[2]; W,H=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (480,270); touch=len(sys.argv)>5 and sys.argv[5]=='1'; lv=sys.argv[6] if len(sys.argv)>6 else '0'; V=[]
    async with async_playwright() as p:
        port=serve(); b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},has_touch=touch,is_mobile=touch,locale='ko-KR'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('[e]',str(e)[:400])); pg.on('console',lambda m:print('[c]',m.text[:300]) if m.type=='error' and '404' not in m.text else None)
        await pg.add_init_script(f'window.__seed=4444;window.__test=true;window.__lv={lv};'); await pg.goto(f'http://127.0.0.1:{port}/index.html#4444'); await pg.wait_for_function('window.__ready===true',timeout=280000)
        await pg.evaluate("async()=>{ const a=window.__game.app; for(let i=0;i<1200&&!(a.came&&a.BO.dressed&&!a.G.hold);i++) await new Promise(r=>setTimeout(r,100)); await a.hidden(); }"); await pg.evaluate(BOT,how)
        print(await pg.evaluate("()=>{ const g=window.__game,app=g.app,HU=app.HU,me=g.me; HU.quiet=true; for(const b of [...HU.list]) HU.gone(b,'x'); const b=HU.born('long',me.x+Math.sin(me.yaw)*1.2,me.z-Math.cos(me.yaw)*1.2,me.yaw+Math.PI); b.mode='hunt'; HU.grab(b); return app.RUN.ring; }")); t0=time.time(); last=None; seen=False; end=0
        while time.time()-t0<420:
            s=await pg.evaluate("()=>{ const g=window.__game,app=g.app,U=app.statues; return [U.on?U.m:'-',U.on?U.round+1:0,U.on?Math.round(U.T):0,document.getElementById('floor').className,app.G.hold,!!app.G.dark,document.getElementById('say').textContent.slice(0,40),JSON.stringify(app.RUN.gone||{}),app.RUN.head,window.__sh.splice(0)]; }")
            if s[9] and (s[0]!='-'): await asyncio.sleep(.12); V.append((s[9][-1]+' '+str(s[2])+'s',cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=90),np.uint8),1)))
            k=(s[0],s[1],s[3],s[4],s[5],s[6]); seen=seen or s[0]!='-'
            if k!=last: print(round(time.time()-t0,1),*s[:9],flush=True); last=k
            if seen and s[0]=='-' and not s[4]:
                end=end or time.time()
                if time.time()-end>5: V.append(('back in the maze',cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=90),np.uint8),1))); break
            await asyncio.sleep(.05)
        print(await pg.evaluate("()=>window.__game.app.statues.log.map(l=>l.join(' ')).join(' | ')")); await b.close()
    if V:
        C=4 if W>H else 6; w=480 if W>H else 240; I=[]
        for n,i in V: i=cv2.resize(i,(w,round(w*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(i,n,(6,i.shape[0]-8),0,.45,(80,230,255),1,cv2.LINE_AA); I.append(i)
        while len(I)%C: I.append(np.zeros_like(I[0]))
        cv2.imwrite(out,np.vstack([np.hstack(I[k:k+C]) for k in range(0,len(I),C)]),[1,86])
asyncio.run(main())
