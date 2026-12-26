# livewalk.py [sec] [lv] : the real thing, in real time, small and slow: calls the elevator and follows the lamps. errors, warnings, and is he ever inside a wall or before an undrawn one
import asyncio,sys,json,time
sys.path.insert(0,'/home/claude/work')
from playwright.async_api import async_playwright
JS="""o=>{ const g=window.__game,{app,G,me,M,HU}=g,H=M.H; app.dev?.unlock?.(); HU.set('off'); const net=HU.net,F=net.make(); const W=window.__w={in:0,min:9,steps:0,calls:0,floors:[app.RUN.lv],pos:[]}; let cur=null,way=null,at=0,press=performance.now()+2500; if(o.lv){ app.RUN.lv=o.lv; M.setSeed(app.RUN.seed,o.lv); app.marks.fresh(); app.fresh(); G.enter(true); app.lift.doors?.(); }
 window.__iv=setInterval(()=>{ const U=app.lift,L=U.at; W.steps++; if(W.floors.at(-1)!==app.RUN.lv) W.floors.push(app.RUN.lv); if(W.steps%60===0) W.pos.push([+me.x.toFixed(1),+me.z.toFixed(1)]); let n=9; for(const r of app.HERE.rects) n=Math.min(n,Math.hypot(me.x-Math.max(r[0],Math.min(me.x,r[2])),me.z-Math.max(r[1],Math.min(me.z,r[3])))); if(!app.hide.on){ W.min=Math.min(W.min,n); if(n<.12) W.in++; }
  if(U.ride){ app.stick.y=0; return; } if(L&&U.within()===L&&L.to===1){ app.stick.y=0; if(!L.ask) L.ask=performance.now()+900; if(performance.now()>L.ask){ U.go(); L.ask=performance.now()+3000; } return; }
  if(performance.now()>press&&!G.hold&&!app.guide.on){ press=performance.now()+4000; U.call(); W.calls++; } const p=app.guide.on; if(p&&p!==cur){ cur=p; way=p.P.map(q=>[q.x,q.z]); at=0; } if(!L||!way){ app.stick.y=0; return; } const q=U.world(L,0,.7), inn=Math.hypot(q[0]-me.x,q[1]-me.z)<1; while(at<way.length&&Math.hypot(way[at][0]-me.x,way[at][1]-me.z)<1.5) at++; const goal=inn?U.world(L,0,-1.1):at<way.length?way[at]:q; net.fill(F,goal[0],goal[1]); const n2=inn?goal:net.next(F,me.x,me.z,14)||goal; let d=(Math.atan2(n2[0]-me.x,-(n2[1]-me.z))-me.ty)%6.2831853; if(d>Math.PI) d-=6.2831853; if(d<-Math.PI) d+=6.2831853; me.ty+=Math.max(-.3,Math.min(.3,d)); app.stick.y=-1; app.stick.fast=true; },50); }"""
async def main():
    sec=float(sys.argv[1]) if len(sys.argv)>1 else 60; lv=int(sys.argv[2]) if len(sys.argv)>2 else 0; E=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333')
        for c in b.contexts[1:]: await c.close()
        c=await b.new_context(viewport={'width':560,'height':260},device_scale_factor=1,has_touch=True,is_mobile=True,locale='ko-KR'); pg=await c.new_page(); pg.on('pageerror',lambda e:E.append('[error] '+str(e)[:400])); pg.on('console',lambda m:E.append('['+m.type+'] '+m.text[:200]) if m.type in('error','warning') and '404' not in m.text and 'GPU stall' not in m.text else None)
        await pg.add_init_script(f"window.__seed={int(sys.argv[3]) if len(sys.argv)>3 else 5};window.__test=true;"); await pg.goto('http://127.0.0.1:8101/index.html'); await pg.wait_for_function('window.__ready===true',timeout=280000); await pg.wait_for_timeout(3000)
        await pg.evaluate(JS,{'lv':lv}); t=time.time(); k=0
        while time.time()-t<sec:
            await pg.wait_for_timeout(sec/4*1000); await pg.screenshot(path=f'/home/claude/out/live_{k}.png'); k+=1
        print(json.dumps(await pg.evaluate("(()=>{ clearInterval(window.__iv); window.__game.app.stick.y=0; return {...window.__w,log:window.__game.app.lift.log.slice(-8).map(l=>l.join(' ')),stat:window.__game.stat().rate}; })()"),ensure_ascii=False)[:1500]); print(len(E),'messages',*sorted(set(E))[:12],sep='\n'); await c.close()
asyncio.run(main())
