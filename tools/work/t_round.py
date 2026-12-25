# the one in the round mirrors, in the running game: t_round.py W H dpr touch name
import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,D,T,name=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]=='1',sys.argv[5]
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e: bad.append(str(e)[:600]))
        await pg.add_init_script('window.__seed=5;window.__test=true;window.__sn=256;'); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=200000); await J("__game.later()"); await pg.wait_for_function("__game.BO.mine===true",timeout=120000); await pg.wait_for_timeout(2500)
        async def shot(n): await pg.screenshot(path=f'shots/{name}_{n}.png',timeout=120000)
        S="(()=>{ const g=__game,r=g.app.round,q=g.OB.on; return ['t',g.G.t.toFixed(1),'live',q&&q.d.toFixed(1),'who',r.who&&[r.who.n,r.who.x&&r.who.x.toFixed(1),r.who.seen?1:0,r.who.lift?'lift '+r.who.saw.toFixed(1):''].join(' '),'say',document.getElementById('say').className+':'+document.getElementById('say').textContent,r.log.slice(-3).map(l=>l.join(' ')).join(' | ')]; })()"
        await J("(()=>{ const g=__game,{app,G,HU,M,me}=g; localStorage.removeItem('b4-head'); HU.mode='off'; HU.next=1e9; G.stirAt=G.echoAt=G.manAt=1e9; G.ask=0; app.phone.off=true; const L=[]; for(let j=-16;j<=16;j++) for(let i=-16;i<=16;i++) for(const t of M.things(i,j)) if(t.k==='cvx') L.push(t); L.sort((a,b)=>Math.hypot(a.x,a.z)-Math.hypot(b.x,b.z)); window.__cv=L; window.__to=(m,d,s=0,turn=0)=>{ const t=L[m],a=Math.sin(t.yaw),c=Math.cos(t.yaw),x=t.x+a*d+c*s,z=t.z+c*d-a*s,yaw=Math.atan2(t.x-x,-(t.z-z))+turn; g.set({x,z,yaw,ty:yaw,pitch:.08,tp:.08,vx:0,vz:0}); }; G.t+=80; })()")
        for n,(m,far,near) in enumerate([(0,8.6,3.0),(6,8.6,2.8),(4,8.0,2.8)]):
            await J(f"__to({m},{far})"); await pg.wait_for_timeout(1600); print(n+1,'far',await J(S)); await J(f"__to({m},{near},.25)"); 
            t=time.time(); seen=False
            while time.time()-t<14:
                await pg.wait_for_timeout(120); s=await J(S)
                if not seen and '1' in str(s[5] or '').split(' ')[2:3]: seen=True; await shot(f'{n+1}seen'); print('   seen',s)
                if s[5] is None and seen: break
                if seen and n<2: await J(f"__to({m},{near},.25,Math.PI)"); await pg.wait_for_timeout(900); print('   turned',await J(S)); await shot(f'{n+1}turned'); break
            await pg.wait_for_timeout(1200); print('   after',await J(S)); await J("__game.G.t+=60")
        await shot('3after')
        # and he rides along
        await J("(()=>{ const g=__game,{app,G,me}=g,U=app.lift; if(!U.at) U.place(6,11); const L=U.at,[x,z]=U.world(L,0,-.95),[x2,z2]=U.world(L,0,1); const yaw=Math.atan2(x2-x,-(z2-z)); g.set({x,z,yaw,ty:yaw,pitch:0,tp:0,vx:0,vz:0}); L.k=L.to=1; L.gap||U.step(.016); })()"); await pg.wait_for_timeout(1500); print('in the lift',await J("[!!__game.app.lift.within(),__game.app.lift.at.gap,__game.app.round.debt]")); await J("__game.app.lift.go()"); t=time.time(); turned=False; done=set()
        while time.time()-t<70:
            await pg.wait_for_timeout(150); r=await J("(()=>{ const R=__game.app.lift.ride; return R?[R.m,+R.t.toFixed(1),R.ev,__game.app.round.who?.lift?1:0]:null; })()")
            if r is None and time.time()-t>4: break
            if r and r[2]=='glass' and r[3] and not turned: print('   boarded',r,await J(S)); await pg.wait_for_timeout(900); await shot('4doors'); turned=True; await J("(()=>{ const g=__game,{app,me}=g,q=app.round.who?.q.p; if(!q) return; const yaw=Math.atan2(q[0]-me.x,-(q[2]-me.z)); g.set({yaw,ty:yaw,pitch:0,tp:0}); })()"); await pg.wait_for_timeout(700); await shot('4glass'); print('   looked',await J(S))
            if turned and r and not r[3] and 'gone' not in done: done.add('gone'); await pg.wait_for_timeout(1500); await shot('4gone'); print('   gone',r,await J(S))
        print('ride over',round(time.time()-t,1),await J("[__game.app.RUN.lv,__game.app.lift.ride,__game.app.round.log.slice(-4).map(l=>l.join(' '))]")); print('problems',bad[:6]); await b.close()
asyncio.run(main())
