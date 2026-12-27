# the picture somebody takes of you, walking and hidden: t_photo.py name seed lv what,what (walk|car|locker)
import asyncio,sys,json,base64
from lib import *
async def main():
    port=serve(); name,SD,LV=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); W=sys.argv[4].split(',')
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':700,'height':480},device_scale_factor=1,has_touch=True,is_mobile=True,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600]))
        await pg.add_init_script("window.__seed=%d;window.__lv=%d;window.__test=true;window.__sn=256;"%(SD,LV)); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=200000); print('ready',flush=True); await J("(()=>{ __game.later(); })()"); print('later',flush=True); await pg.wait_for_function("__game.BO.dressed===true&&__game.app.self?.ready?.()",timeout=120000)
        print('dressed',flush=True)
        for n,what in enumerate(W):
            r=await pg.evaluate("""async what=>{ const g=__game,{app,G,HU,me,M,HERE}=g,H=M.H; HU.none=true; HU.next=1e9; G.echoAt=G.manAt=1e9; G.ask=0; G.hold=false; if(app.hide.on){ app.hide.leave(true); app.hide.reset?.(); } G.hold=true; const rnd=(a,b)=>a+Math.random()*(b-a), cars=['kiri10','kiri86','milano','shvan','cover']; let ok=null; for(let q=0;q<900&&!ok;q++){ const i=Math.floor(rnd(-20,20)),j=Math.floor(rnd(-20,20)); if(Math.abs(i)<3&&Math.abs(j)<3) continue; HERE.i=1e9; app.around(i,j); if(what==='walk'){ me.x=(i+.5)*H; me.z=(j+.5)*H; if(M.free(me.x-.4,me.z-.4,me.x+.4,me.z+.4)&&M.floorLight(me.x,me.z)>.05){ me.yaw=me.ty=rnd(-3,3); ok={k:'walk'}; } continue; } const L=HERE.items.filter(t=>what==='car'?cars.includes(t.k):t.k==='locker'); for(const t of L.sort(()=>Math.random()-.5)){ const cx=t.cx??t.x,cz=t.cz??t.z; for(let k=0;k<14&&!ok;k++){ const a=rnd(-3.14,3.14), d=what==='car'?rnd(1.5,2.9):rnd(.8,1.3), x=cx+Math.sin(a)*d, z=cz+Math.cos(a)*d; if(!M.free(x-.35,z-.35,x+.35,z+.35)||HERE.rects.some(r=>x>r[0]-.3&&x<r[2]+.3&&z>r[1]-.3&&z<r[3]+.3)||M.floorLight(x,z)<.03) continue; me.x=x; me.z=z; me.yaw=me.ty=Math.atan2(cx-x,-(cz-z)); me.pitch=me.tp=-.03; me.vx=me.vz=0; app.around(Math.floor(x/H),Math.floor(z/H)); const f=app.hide.find(); if(f&&f.t===t) ok=t; } if(ok) break; } } if(!ok) return null; me.pitch=me.tp=-.03; await app.light(); G.hold=false; if(what!=='walk') app.hide.enter(app.hide.find()); return [ok.k,+me.x.toFixed(1),+me.z.toFixed(1)]; }""",what)
            print(what,r); 
            if not r: continue
            await pg.wait_for_timeout(9000); await pg.screenshot(path=f'/tmp/lay/{name}_{n}s.png',timeout=120000)
            u=await J("(()=>{ const g=__game,c=g.app.phone.behind(); return c?c.toDataURL('image/png'):''; })()"); print('photo',len(u),await J("JSON.stringify([!!__game.app.hide.on,!!__game.app.hide.moving(),+__game.me.x.toFixed(2),+__game.me.z.toFixed(2),__game.me.eye])"))
            if u: open(f'/tmp/lay/{name}_{n}p.png','wb').write(base64.b64decode(u.split(',')[1]))
        print('problems',bad[:5]); await b.close()
asyncio.run(main())
