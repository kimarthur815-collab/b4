# what one talks about is looked at, in pictures: t_look.py W H name touch seed what(car|locker|bat|warn) lv
import asyncio,sys,json
from lib import *
async def main():
    port=serve(); W,H,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; T=sys.argv[4]=='1'; SD=int(sys.argv[5]); WH=sys.argv[6]; LV=int(sys.argv[7]) if len(sys.argv)>7 else 0
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,has_touch=T,is_mobile=T,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600]))
        await pg.add_init_script("window.__seed=%d;window.__lv=%d;window.__test=true;window.__sn=256;"%(SD,LV)); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s: pg.evaluate(s)
        await pg.wait_for_function("window.__ready===true",timeout=200000)
        async def shot(n): await pg.screenshot(path=f'/tmp/lay/{name}_{n}.png',timeout=120000)
        r=await pg.evaluate("""async what=>{ const g=__game,{app,G,HU,me,M,HERE,walk}=g,H=M.H; HU.none=true; HU.next=1e9; G.echoAt=G.manAt=1e9; G.ask=0; G.hold=true; const rnd=(a,b)=>a+Math.random()*(b-a), cars=['kiri10','kiri86','milano','shvan','cover']; let ok=null; if(what==='warn') app.gear.bat=1; else if(what==='bat') app.gear.bat=.5;
          for(let q=0;q<900&&!ok;q++){ const i=Math.floor(rnd(-20,20)),j=Math.floor(rnd(-20,20)); if(Math.abs(i)<3&&Math.abs(j)<3) continue; HERE.i=1e9; app.around(i,j); const L=HERE.items.filter(t=>what==='car'?cars.includes(t.k):what==='locker'?t.k==='locker':t.k==='ebox'); for(const t of L.sort(()=>Math.random()-.5)){ const cx=t.cx??t.x,cz=t.cz??t.z; for(let k=0;k<14&&!ok;k++){ const a=rnd(-3.14,3.14), d=what==='warn'?rnd(3.5,6.5):what==='car'?rnd(1.5,2.9):rnd(.8,1.3), x=cx+Math.sin(a)*d, z=cz+Math.cos(a)*d; if(!M.free(x-.35,z-.35,x+.35,z+.35)||HERE.rects.some(r=>x>r[0]-.3&&x<r[2]+.3&&z>r[1]-.3&&z<r[3]+.3)||M.floorLight(x,z)<.05) continue; me.x=x; me.z=z; me.yaw=me.ty=Math.atan2(cx-x,-(cz-z))+(Math.random()<.5?-1:1)*rnd(.55,.9); me.pitch=me.tp=-.03; me.vx=me.vz=0; app.around(Math.floor(x/H),Math.floor(z/H)); if(what==='warn'){ const yaw=t.d[3]; if(-((cx-x)*Math.sin(yaw)+(cz-z)*Math.cos(yaw))/d<.4||!M.sees([x,1.55,z],[cx+Math.sin(yaw)*.12,1.24,cz+Math.cos(yaw)*.12],12)) continue; ok=t; break; } const f=what==='bat'?app.gear.find():app.hide.find(); if(f&&f.t===t) ok=t; } if(ok) break; } } if(!ok) return null; app.lift.shut?.(); await app.light(); if(what==='warn'){ app.lampOn(); app.gear.bat=.17; app.gear.warn=0; } return [ok.k,+me.x.toFixed(1),+me.z.toFixed(1)]; }""",WH)
        print(WH,r)
        if r:
            await pg.wait_for_timeout(300); await shot('a'); await J("(()=>{ __game.G.hold=false; window.__t0=__game.G.t; %s })()"%("__game.app.gear.bat=.1601;" if WH=='warn' else '')); began=False; k=0
            for n in range(400):
                s=json.loads(await J("(()=>{ const g=__game,T=g.HU.turning(); return JSON.stringify([+(g.G.t-window.__t0).toFixed(2),T?+(T.t-T.in).toFixed(2):null,T?T.hold:null,+g.me.yaw.toFixed(2),+g.me.pitch.toFixed(2),document.getElementById('say').className?document.getElementById('say').textContent:'',document.getElementById('act').hidden?'':document.getElementById('act').textContent]); })()"))
                if s[1] is not None and not began: began=True; print('begins',s)
                if began and k==0 and s[1] is not None and s[1]>.5: k=1; print('there',s); await shot('b')
                if began and s[1] is None: print('back',s); await shot('c'); break
                if s[0]>14: print('never',s); break
                await pg.wait_for_timeout(40)
        print('problems',bad[:5]); await b.close()
asyncio.run(main())
