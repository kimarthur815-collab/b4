# the last floor in the running game: the dark comes up from behind, over the player, and the light comes back. t_night.py W H dpr touch name
import asyncio,sys,time
from lib import *
async def main():
    port=serve(); W,H,D,T,name=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]=='1',sys.argv[5]
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e: bad.append(str(e)[:600]))
        await pg.add_init_script('window.__seed=5;window.__test=true;window.__sn=256;window.__lv=3;'); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=200000); await J("__game.later()"); await pg.wait_for_function("__game.BO.mine===true",timeout=120000); await pg.wait_for_timeout(1500)
        print('floor',await J("__game.app.RUN.lv"),await J("""(()=>{ const g=__game,{app,G,HU,me}=g; localStorage.removeItem('b4-head'); window.__say=[]; new MutationObserver(()=>{ const e=document.getElementById('say'); const s=e.className+':'+e.textContent; if(window.__say[window.__say.length-1]!==s&&e.className==='on') window.__say.push(s); }).observe(document.getElementById('say'),{attributes:true,childList:true,characterData:true,subtree:true}); HU.mode='off'; HU.next=1e9; G.stirAt=G.echoAt=G.manAt=1e9; G.ask=0; app.night.enter(); G.t+=14; const q=app.guide.on; app.lift.call(); return [me.x,me.z,app.lift.at?.x,app.lift.at?.z,!!app.guide.on]; })()"""))
        # walk a little way along so that there is a behind
        await J("(()=>{ const g=__game,{app,me}=g,L=app.lift.at; const P=(app.guide.on?.P||[]).slice(4,7)[0]; if(P) g.set({x:P.x,z:P.z,vx:0,vz:0}); })()"); await pg.wait_for_timeout(3000)
        st="(()=>{ const a=__game.app,n=a.night,m=__game.me; return [+n.r.toFixed(1),+(n.gap()??0).toFixed(1),+n.at(m.x,m.z).toFixed(2),+n.deep.toFixed(1),+__game.G.t.toFixed(1)]; })()"
        async def fwd(cond,maxs=60):
            return await J(f"(()=>{{ const a=__game.app,n=a.night; let k=0; while(k<{maxs}/.05&&!({cond})){{ n.step(.05); __game.G.t+=.05; k++; }} return k*.05; }})()")
        # look back at where it comes from
        await J("(()=>{ const g=__game,me=g.me,n=g.app.night; g.app.lift.from; })()")
        print('fast forward',await fwd("n.r>0&&n.gap()<9"),await J(st)); await J("(()=>{ const g=__game,L=g.app.lift.from,me=g.me; const y=Math.atan2(L.x-me.x,-(L.z-me.z)); g.set({yaw:y,ty:y}); })()"); await pg.wait_for_timeout(1500); await pg.screenshot(path=f'shots/{name}_near.png',timeout=120000)
        r0=(await J(st))[0]; t=time.time(); n=0
        while time.time()-t<80 and n<2:
            await pg.wait_for_timeout(60); s=await J(st)
            if s[0]!=r0: r0=s[0]; n+=1; await pg.wait_for_timeout(700); print('step',await J(st)); await pg.screenshot(path=f'shots/{name}_step{n}.png',timeout=120000)
        print('fast forward',await fwd("n.gap()<-5"),await J(st)); await pg.wait_for_timeout(6000); print('in it',await J(st)); await pg.screenshot(path=f'shots/{name}_in.png',timeout=120000)
        print('fast forward',await fwd("n.log.some(l=>l[1]==='light again')"),await J(st)); await pg.wait_for_timeout(5000); print('light',await J(st)); await pg.screenshot(path=f'shots/{name}_light.png',timeout=120000)
        print('log',await J("__game.app.night.log.map(l=>l.join(' '))")); print('said',await J("window.__say")); print('problems',bad[:6]); await b.close()
asyncio.run(main())
