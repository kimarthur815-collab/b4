# a round mirror from far and near: t_cvx.py W H name touch seed lv d,d,... [side offset m] [person 0|1]
import asyncio,sys,json
from lib import *
async def main():
    port=serve(); W,H,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; T=sys.argv[4]=='1'; SD=int(sys.argv[5]); LV=int(sys.argv[6]); DS=[float(x) for x in sys.argv[7].split(',')]; OFF=float(sys.argv[8]) if len(sys.argv)>8 else 0; MAN=len(sys.argv)>9 and sys.argv[9]=='1'
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600]))
        await pg.add_init_script("window.__seed=%d;window.__lv=%d;window.__test=true;window.__sn=256;"%(SD,LV)); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=200000); await J("__game.later()"); await pg.wait_for_function("__game.BO.dressed===true&&__game.app.self?.ready?.()",timeout=120000)
        r=await pg.evaluate("""async ([DS,OFF])=>{ const g=__game,{app,G,HU,me,M,HERE}=g,H=M.H; HU.none=true; HU.next=1e9; G.echoAt=G.manAt=1e9; G.ask=0; G.hold=true; const near=Math.min(...DS), far=Math.max(...DS); let best=null; for(let j=-14;j<=14;j++) for(let i=-14;i<=14;i++) for(const t of M.things(i,j)) if(t.k==='cvx'){ const s=Math.sin(t.yaw??t.d?.[3]??0), k=Math.cos(t.yaw??t.d?.[3]??0); let ok=true; for(let d=near;d<=far;d+=.4){ const x=t.x+s*d+k*OFF, z=t.z+k*d-s*OFF; if(!M.free(x-.3,z-.3,x+.3,z+.3)||!M.sees([x,1.6,z],[t.x+s*.25,2.1,t.z+k*.25],14)) ok=false; } if(!ok) continue; const l=M.floorLight(t.x+s*2,t.z+k*2); if(!best||l>best.l) best={l,x:t.x,y:t.y,z:t.z,s,k,i,j}; } window.__m=best; if(!best) return null; me.x=best.x+best.s*DS[0]+best.k*OFF; me.z=best.z+best.k*DS[0]-best.s*OFF; app.around(Math.floor(me.x/H),Math.floor(me.z/H)); await app.light(); return best; }""",[DS,OFF]); print(json.dumps(r))
        if r:
            for d in DS:
                await pg.evaluate("""([d,OFF,AIM,LIT,TURN])=>{ const g=__game,{app,G,me}=g,m=window.__m; if(LIT) app.lampOn(); else app.lampOff(); me.x=m.x+m.s*d+m.k*OFF; me.z=m.z+m.k*d-m.s*OFF; me.vx=me.vz=0; me.yaw=me.ty=TURN+Math.atan2(m.x+m.s*.19-me.x,-(m.z+m.k*.19-me.z)); me.pitch=me.tp=Math.atan2(m.y+AIM-1.62,Math.hypot(m.x+m.s*.19-me.x,m.z+m.k*.19-me.z)); G.hold=false; }""",[d,OFF,float(os.environ.get('AIM','0')),int(os.environ.get('LIT','0')),float(os.environ.get('TURN','0'))]); await pg.wait_for_timeout(1800)
                if MAN: print(await J("(()=>{ const g=__game,{app}=g,q=app.round.live(); if(!q) return 'no'; app.round.enter(); app.round.who={q,n:%d,t:0,x:0,z:0,yaw:0,idle:0,tap:1}; return 'man'; })()"%int(os.environ.get('N','1')))); await pg.wait_for_timeout(700)
                await pg.wait_for_timeout(900); print(d,await J("(()=>{ const g=__game,m=window.__m; return JSON.stringify([+g.me.x.toFixed(2),+g.me.z.toFixed(2),'pitch',+g.me.pitch.toFixed(2),'d',+Math.hypot(m.x+m.s*.19-g.cam.x,m.y-g.cam.y,m.z+m.k*.19-g.cam.z).toFixed(2),'on',!!g.app.round.live()]); })()")); await pg.screenshot(path=f'/tmp/lay/{name}_{d}.png',timeout=120000)
        print('problems',bad[:5]); await b.close()
asyncio.run(main())
