# one place, one look: helpshot2.py seed W H dpr out.png dyaw dpitch wave dx dz k side back
import asyncio,sys,json
from lib import *
A=sys.argv
async def main():
    port=serve()
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':int(A[2]),'height':int(A[3])},device_scale_factor=float(A[4]),locale='ko-KR'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('E',str(e)[:300]))
        await pg.add_init_script("window.__seed=%s;window.__lv=0;window.__still=true;window.__sn=512;"%A[1]); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function("window.__ready===true",timeout=200000)
        print(await pg.evaluate("""async([dy,dp,w,dx_,dz_])=>{ const g=__game,{app,G,HU,me,M,cam}=g; HU.none=true; const L=app.lift.at||app.lift.place(8,12,{fix:true,S:new Set()}); Object.assign(me,{x:1.675,z:2.6}); const o=app.guide.run(L), P=o.P; let best=[]; for(let k=0;k<P.length-4;k++){ const a=P[k],q=P[k+1],dx=q.x-a.x,dz=q.z-a.z,l=Math.hypot(dx,dz)||1; for(const back of [1.2,2.2,3.2]) for(const side of [-.6,0,.6]){ const x=a.x-dx/l*back+dz/l*side, z=a.z-dz/l*back-dx/l*side; if(!M.free(x-.3,z-.3,x+.3,z+.3)||!M.sees([x,1.55,z],[a.x,2.3,a.z],11)) continue; let n=0; for(let m=k;m<Math.min(P.length,k+9);m++){ const s=P[m]; if(M.sees([x,1.55,z],[s.x,2.3,s.z],14)) n++; else break; } best.push([n+(Math.abs(side)>.1?.2:0),k,x,z]); } } best.sort((a,b)=>b[0]-a[0]); const [n,k,x,z]=best[0], T=P[Math.min(P.length-1,k+Math.floor(n)-1)]; Object.assign(me,{x:x+dx_,z:z+dz_,yaw:Math.atan2(T.x-x,-(T.z-z))+dy,pitch:.10+dp}); me.ty=me.yaw; me.tp=me.pitch; app.around(Math.floor(x/M.H),Math.floor(z/M.H)); await g.relight(); for(const e of document.querySelectorAll('#stage > *')) if(e.tagName!=='CANVAS'&&!e.querySelector('canvas')) e.style.visibility='hidden'; app.guide.on=o; o.t=o.P.length*.1+.5+w; app.guide.step(.001); for(let q=0;q<4;q++){ g.look(); app.guide.light(); g.draw(3); } return JSON.stringify([x,z,me.yaw]); }""",[float(v) for v in A[6:11]])); await pg.wait_for_timeout(300); await pg.screenshot(path=A[5],timeout=90000); await b.close()
asyncio.run(main())
