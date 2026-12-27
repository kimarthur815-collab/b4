# three lost games: the third one takes one back to the very top. t_three.py W H name touch [lv of the second and third=2]
import asyncio,sys,time,json
from lib import *
async def main():
    port=serve(); W,H,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; T=sys.argv[4]=='1'; LV=int(sys.argv[5]) if len(sys.argv)>5 else 2
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600]))
        await pg.add_init_script('window.__seed=48213;window.__test=true;window.__sn=256;'); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=200000); await J("__game.later()"); await pg.wait_for_function("__game.BO.dressed===true&&__game.app.card.ready===true",timeout=120000); print('dressed, cards there')
        async def shot(n): await pg.screenshot(path=f'/tmp/lay/{name}_{n}.png',timeout=120000)
        S="""(()=>{ const g=__game,G=g.G,app=g.app,R=app.RUN; return JSON.stringify({t:+G.t.toFixed(1),hold:G.hold,dark:!!G.dark,lv:R.lv,n:R.n,c:R.c,cl:R.cl,gone:R.gone,mitt:R.mitt,beam:R.beam,time:Math.round(R.t),card:document.getElementById('card')?.className,txt:document.querySelector('#card b')?.textContent,floor:document.getElementById('floor').className,door:app.lift.from?+app.lift.from.k.toFixed(2):null,first:app.lift.first?+app.lift.first.t.toFixed(1):null,at:!!app.lift.at,bake:g.bake.left(),say:document.getElementById('say').className+':'+document.getElementById('say').textContent,saved:JSON.parse(localStorage.getItem('b4-maze2')||'null')}); })()"""
        # a game of one second that one always loses
        await J("""(()=>{ const g=__game,{app,G,HU}=g; HU.next=HU.rest=1e9; HU.none=true; G.stirAt=G.echoAt=G.manAt=1e9; G.hold=false; app.box.bout=async(who,ready)=>{ ready(); await new Promise(r=>setTimeout(r,900)); return false; }; app.box.end=()=>{}; G.plays=()=>null; window.__log=[]; })()""")
        async def lose(k,who):
            print('--- loss',k,who); await J("w=>{ const g=__game; g.G.hold=true; g.app.release(); window.__done=false; g.G.bout(w,()=>{ for(const b of [...g.HU.list]) g.HU.gone(b,'test'); }).then(()=>window.__done=true); }",who) if False else await pg.evaluate("w=>{ const g=__game; g.G.hold=true; g.app.release(); window.__done=false; g.G.bout(w,()=>{ for(const b of [...g.HU.list]) g.HU.gone(b,'test'); }).then(()=>window.__done=true); }",who)
            t=time.time(); last=''; seen=set()
            while time.time()-t<60:
                s=json.loads(await J(S)); key=(s['card'] or '')+'|'+(s['txt'] or '')+'|'+s['floor']+'|'+str(s['dark'])
                if key!=last: print(round(time.time()-t,2),key,'n',s['n'],'lv',s['lv']); last=key
                if s['card']=='on' and s['txt'] not in seen: seen.add(s['txt']); await pg.wait_for_timeout(1300); await shot(f'{k}_{len(seen)}')
                if await J('window.__done'): break
                await pg.wait_for_timeout(40)
            print(round(time.time()-t,2),'awake',await J(S)); await pg.wait_for_timeout(3300); await shot(f'{k}_awake'); print('said',await J("document.getElementById('say').textContent")); await pg.wait_for_timeout(4200); print('then',await J("document.getElementById('say').textContent"),await J('JSON.stringify([__game.app.lift.from?.k,__game.G.log.slice(-6)])'))
        await lose(1,'boxer')
        await J("(async()=>{ const g=__game,{app,M,G}=g,R=app.RUN; R.lv=%d; R.t=321; R.gone={guard:0}; G.mine(()=>app.burst.give()); G.view=null; app.save(); M.setSeed(R.seed,R.lv); app.marks.fresh(); app.fresh(); G.enter(false); await app.light(); app.lift.doors(); })()"%LV); await pg.wait_for_timeout(2500); print('moved',await J(S))
        await lose(2,'crawler'); await lose(3,'woman')
        await pg.evaluate("document.getElementById('halt').click()"); await pg.wait_for_timeout(600); print('menu',await J("document.getElementById('here').innerText.replace(/\\n/g,' ')")); print('problems',bad[:8]); await b.close()
asyncio.run(main())
