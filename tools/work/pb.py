# the same two stand against each other in many places of the car park: is there light enough everywhere? pb.py out.jpg "guard long" n [js]
import asyncio,os,sys,cv2,numpy as np
from playwright.async_api import async_playwright
src=open('/home/claude/work/dl.py').read().split('async def main')[0]; exec(src)
MOVE="""async n=>{ const g=window.__game,app=g.app,M=g.M,me=g.me; if(app.deal?.on) app.deal.end(); const net=app.HU.net; const P=window.__P??=(()=>{ let s=7; const r=()=>(s=(s*16807)%2147483647)/2147483647, L=[]; for(let q=0;q<4000&&L.length<40;q++){ const i=Math.floor(r()*24-12), j=Math.floor(r()*24-12), x=(i+.5)*M.H, z=(j+.5)*M.H; if(M.isCabin(i,j)||!M.free(x-.8,z-.8,x+.8,z+.8)||L.some(p=>Math.hypot(p[0]-x,p[1]-z)<24)) continue; L.push([x,z]); } return L; })(); const [x,z]=P[n%P.length]; g.set({x,z,yaw:0,ty:0,pitch:0,tp:0,vx:0,vz:0}); app.around(Math.floor(x/M.H),Math.floor(z/M.H)); await g.relight(); return [x,z]; }"""
async def main():
    out,who,n=sys.argv[1],sys.argv[2].split(),int(sys.argv[3]); js=sys.argv[4] if len(sys.argv)>4 else ''; V=[]; fight=open('/home/claude/deal/fight.js').read()
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:400])); pg.on('console',lambda m:print('[c]',m.text[:300]) if m.type in('error','warning') else None)
        await pg.evaluate("([a,b,c])=>{ window.__silent=true; window.__met=true; window.__A=b; window.__B=c; window.__auto=null; }",[1,*who])
        for k in range(n):
            at=await pg.evaluate(MOVE,k); r=await pg.evaluate(INIT,'app.pixel=248;'+fight+';U.px.shut=0;'+js); s=await pg.evaluate(STEP,[1.0,DT,'']); e=await pg.evaluate(SEEN); L=await pg.evaluate("()=>{ const D=window.__game.app.deal.debug(), M=window.__game.M; return [D.spot(-.55,1.6),D.spot(.55,3.5),D.spot(-.18,5.9)].map(p=>+M.floorLight(p[0],p[2]).toFixed(4)); }")
            a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=93),np.uint8),1); g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); h,w=g.shape; m=g[int(h*.12):int(h*.72)].mean(); print(k,[round(v) for v in at],r[2] if isinstance(r,list) else r,'light',L,'mean %.1f'%m,e if e[0] or e[1] else ''); cv2.putText(a,f'{k} light {L[0]} {L[1]} mean {m:.0f}',(8,h-10),0,.6,(80,220,255),2); V.append(cv2.resize(a,(BIG,round(BIG*h/w)),interpolation=cv2.INTER_AREA))
    C=int(os.environ.get('SHOW','4'))
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite(out,np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,88])
asyncio.run(main())
