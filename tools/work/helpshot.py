# the first picture of the help: a row of green lamps leading away. helpshot.py seed,seed,... -> /tmp/lay/hs_*.png
import asyncio,sys,json
from lib import *
async def main():
    port=serve(); seeds=[int(s) for s in sys.argv[1].split(',')]
    async with async_playwright() as p:
        b=await browser(p); 
        for sd in seeds:
            c=await b.new_context(viewport={'width':960,'height':640},device_scale_factor=1,locale='ko-KR'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('E',str(e)[:300]))
            await pg.add_init_script("window.__seed=%d;window.__lv=0;window.__still=true;window.__sn=256;"%sd); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function("window.__ready===true",timeout=200000)
            r=await pg.evaluate("""async()=>{ const g=__game,{app,G,HU,me,M,cam}=g; HU.none=true; const p0=[1.675,2.6]; let best=[]; const L=app.lift.at||app.lift.place(8,12,{fix:true,S:new Set()}); if(!L) return 'no lift'; Object.assign(me,{x:p0[0],z:p0[1]}); const o=app.guide.run(L); if(!o) return 'no way'; const P=o.P; for(let k=0;k<P.length-4;k++){ const a=P[k],q=P[k+1],dx=q.x-a.x,dz=q.z-a.z,l=Math.hypot(dx,dz)||1; for(const back of [1.2,2.2,3.2]) for(const side of [-.6,0,.6]){ const x=a.x-dx/l*back+dz/l*side, z=a.z-dz/l*back-dx/l*side; if(!M.free(x-.3,z-.3,x+.3,z+.3)||!M.sees([x,1.55,z],[a.x,2.3,a.z],11)) continue; let n=0; for(let m=k;m<Math.min(P.length,k+9);m++){ const s=P[m]; if(M.sees([x,1.55,z],[s.x,2.3,s.z],14)) n++; else break; } best.push([n+(Math.abs(side)>.1?.2:0),k,x,z]); } } best.sort((a,b)=>b[0]-a[0]); if(!best.length) return 'none'; const [n,k,x,z]=best[0], T=P[Math.min(P.length-1,k+Math.floor(n)-1)]; Object.assign(me,{x,z,yaw:Math.atan2(T.x-x,-(T.z-z)),pitch:.10}); me.ty=me.yaw; me.tp=me.pitch; app.around(Math.floor(x/M.H),Math.floor(z/M.H)); await g.relight(); window.__o=o; return [n,k,+x.toFixed(2),+z.toFixed(2),P.length]; }""")
            print(sd,r)
            if isinstance(r,list):
                print(await pg.evaluate("()=>{ const g=__game,{app}=g,o=window.__o; app.guide.on=o; o.t=o.P.length*.1+.3; for(const q of [1,2,3]) g.settle(.05); app.guide.step(.001); for(let k=0;k<4;k++){ g.look(); app.guide.light(); } return JSON.stringify(g.draw(3)); }")); await pg.wait_for_timeout(300); await pg.screenshot(path=f'/tmp/lay/hs_{sd}.png',timeout=90000)
            await c.close()
        await b.close()
asyncio.run(main())
