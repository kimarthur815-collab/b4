# real time, own browser: tries the suspicious things one after the other
import asyncio,sys,json,time
sys.path.insert(0,'/home/claude/work'); from lib import *
WHICH=sys.argv[1].split(',') if len(sys.argv)>1 else list('ABCDEFG')
async def fresh(b,port,w=320,h=180,touch=False,lv=0):
    c=await b.new_context(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch,locale='ko-KR'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('  [e]',str(e)[:400])); pg.on('console',lambda m:print('  [c]',m.text[:300]) if m.type=='error' and '404' not in m.text else None)
    await pg.add_init_script(f'window.__seed=4444;window.__test=true;window.__lv={lv};'); await pg.goto(f'http://127.0.0.1:{port}/index.html#4444'); await pg.wait_for_function('window.__ready===true',timeout=280000)
    await pg.evaluate("async()=>{ const a=window.__game.app; for(let i=0;i<1200&&!(a.came&&a.BO.dressed&&!a.G.hold);i++) await new Promise(r=>setTimeout(r,100)); await a.hidden(); a.HU.quiet=true; for(const b of [...a.HU.list]) a.HU.gone(b,'x'); }"); return c,pg
ST="()=>{ const a=window.__game.app,G=a.G,X=a.playing?.(); return {hold:G.hold,dark:!!G.dark,stat:a.statues.on+':'+a.statues.m,seek:a.seek.on+':'+a.seek.m,beat:a.beat.on+':'+a.beat.m,floor:document.getElementById('floor').className,quit:!!G.quit,film:a.film.on,body:document.body.className,t:+G.t.toFixed(1)}; }"
async def main():
    async with async_playwright() as p:
        port=serve(); b=await browser(p)
        if 'A' in WHICH:
            print('A  leaving in the middle of a film piece'); c,pg=await fresh(b,port)
            await pg.evaluate("()=>{ const a=window.__game.app; a.RUN.dev=true; a.G.hold=true; a.G.bout('guard',()=>{}); }")
            await pg.wait_for_function("()=>window.__game.app.seek.on&&window.__game.app.seek.m==='go'",timeout=60000)
            await pg.evaluate("()=>{ const a=window.__game.app,U=a.seek,me=window.__game.me,g=U.g; window.__iv=setInterval(()=>{ if(U.m!=='go') return clearInterval(window.__iv); const y=g.yaw; me.x=g.x+Math.sin(y)*1.4; me.z=g.z-Math.cos(y)*1.4; me.yaw=me.ty=Math.atan2(g.x-me.x,-(g.z-me.z)); me.pitch=me.tp=Math.atan2(.65-1.6,1.4); },30); }")
            ok=True
            try: await pg.wait_for_function("()=>window.__game.app.film.on",timeout=40000)
            except Exception as e: ok=False; print('  no film',await pg.evaluate(ST))
            if ok: await asyncio.sleep(1.5); await pg.evaluate("()=>window.__game.app.G.quit()"); await asyncio.sleep(14); print('  after quitting:',await pg.evaluate(ST))
            await c.close()
        if 'B' in WHICH:
            print('B  leaving before the game has begun'); c,pg=await fresh(b,port)
            r=await pg.evaluate("async()=>{ const a=window.__game.app,G=a.G,W=ms=>new Promise(r=>setTimeout(r,ms)); a.dev.unlock(); G.hold=true; G.bout('long',()=>{}); await W(900); const early=!!G.quit; a.dev.toggle(); await W(300); const list=a.dev.on; for(let i=0;i<900&&!a.statues.on;i++) await W(20); await W(500); const on=a.statues.on; a.dev.toggle(); for(let i=0;i<200&&!a.dev.on;i++) await W(30); return {early,list,on,listAfter:a.dev.on,still:a.statues.on}; }"); print('  ',r); await pg.evaluate("()=>window.__game.app.dev.close()"); await asyncio.sleep(3); print('  after:',await pg.evaluate(ST)); await c.close()
        if 'C' in WHICH:
            print('C  somebody at the edge of the light, and no breath left'); c,pg=await fresh(b,port)
            print(' ',await pg.evaluate("async()=>{ const a=window.__game.app,G=a.G; for(let i=0;i<200&&!G.stand();i++) await new Promise(r=>setTimeout(r,20)); for(let i=0;i<50&&!a.HERE.extra.length;i++) await new Promise(r=>setTimeout(r,30)); a.gear.tired=true; a.gear.wind=0; await new Promise(r=>setTimeout(r,80)); G.hold=true; G.bout('guard',()=>{}); for(let i=0;i<900&&!(a.seek.on&&a.seek.m==='go');i++) await new Promise(r=>setTimeout(r,30)); a.keys.KeyW=a.keys.ShiftLeft=true; let v=0; for(let i=0;i<80;i++){ await new Promise(r=>setTimeout(r,30)); v=Math.max(v,Math.hypot(a.me.vx,a.me.vz)); } a.keys.KeyW=a.keys.ShiftLeft=false; const w=document.getElementById('wind'); return {man:!!G.man,extra:a.HERE.extra.length,tired:a.gear.tired,topSpeed:+v.toFixed(2),wind:w.className,seen:getComputedStyle(w).visibility}; }")); await c.close()
        if 'D' in WHICH:
            print('D  a phone held upright'); c,pg=await fresh(b,port,360,760,True)
            print(' ',await pg.evaluate("async()=>{ const a=window.__game.app,G=a.G; G.hold=true; G.bout('long',()=>{}); for(let i=0;i<900&&!(a.statues.on&&document.querySelectorAll('#flower span').length>8);i++) await new Promise(r=>setTimeout(r,30)); const e=document.getElementById('flower'),r=e.getBoundingClientRect(),s=document.getElementById('say').getBoundingClientRect(); return {parent:e.parentElement.id||e.parentElement.tagName,box:[r.x,r.y,r.width,r.height].map(Math.round),say:[s.x,s.y,s.width,s.height].map(Math.round),font:getComputedStyle(e).fontSize}; }")); await pg.screenshot(path='/tmp/D.png'); await c.close()
        if 'E' in WHICH:
            print('E  the last floor, where the lamps go out from behind'); c,pg=await fresh(b,port,lv=3)
            print(' ',await pg.evaluate("async()=>{ const a=window.__game.app,G=a.G,N=a.night; N.set(a.me.x,a.me.z,60,false); G.hold=true; G.bout('long',()=>{}); for(let i=0;i<900&&!(a.statues.on&&a.statues.m==='line');i++) await new Promise(r=>setTimeout(r,30)); const f=a.statues.f; return {r:N.r,lightAtHim:+N.at(f.x,f.z).toFixed(3),lightAtMe:+N.at(a.me.x,a.me.z).toFixed(3)}; }")); await c.close()
        if 'F' in WHICH:
            print('F  walking on while he speaks at the end'); c,pg=await fresh(b,port)
            print(' ',await pg.evaluate("async()=>{ const a=window.__game.app,G=a.G,me=a.me,U=a.statues; G.hold=true; G.bout('long',()=>{}); for(let i=0;i<900&&!(U.on&&U.m==='line');i++) await new Promise(r=>setTimeout(r,30)); U.r&&(U.round=2); me.x=U.f.x+U.A.dx*1.3; me.z=U.f.z+U.A.dz*1.3; for(let i=0;i<300&&U.m!=='met';i++) await new Promise(r=>setTimeout(r,30)); const x=me.x,z=me.z; a.keys.KeyS=true; await new Promise(r=>setTimeout(r,6000)); a.keys.KeyS=false; return {m:U.m,moved:+Math.hypot(me.x-x,me.z-z).toFixed(2)}; }")); await c.close()
        await b.close()
asyncio.run(main())
