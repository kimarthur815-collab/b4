# gshot.py g5|l5 [frames] : the last picture of each film, taken in the game itself
import asyncio,sys,json,cv2,numpy as np,os,time
from playwright.async_api import async_playwright
JS="""(()=>{ const g=window.__game,{app}=g, ss=(a,b,x)=>{ const t=Math.max(0,Math.min(1,(x-a)/(b-a))); return t*t*(3-2*t); }; g.fx({hand:false,grain:false}); 
 window.__g5=t=>{ const f=G5,C=[g.cam.x,g.cam.y,g.cam.z]; L5.on=false; f.on=true; f.y=0; f.rest(); const back=t<2.42; f.x=back?10.3:9.35; f.z=back?5.42:5.36; f.yaw=back?Math.PI/2+.10*Math.sin(t*1.4):-Math.PI/2+.05; if(back) f.pose('b-stance',t*1.15); else { f.pose('look',.6); f.pose('b-stance',t*.6,ss(2.80,3.12,t)*.97+.0001); }
   for(const [a,k,v] of [[.06,'b-jab',1.05],[.70,'b-cross',1.0],[1.28,'b-hook',1.35]]){ const d=f.F.clips[k].d/v,q=t-a; if(q>0&&q<d&&back){ const w=ss(0,.09,q)*(1-ss(d-.24,d,q)); f.pose(k,q*v,w); } }
   if(back){ const k=ss(1.98,2.34,t); if(k>0) f.look(C,k,1.75,.10*k); } else f.look(C,.9,.9,.10); f.fk(); f.send(); };
 window.__l5=t=>{ const T=[[0,4.3],[.62,6.7],[1.24,9.02]]; let x=4.3; for(const [a,b] of T) if(t>=a) x=b; const k=1.14*ss(1.62,2.72,t)+.014*Math.sin(t*23)*ss(2.6,2.8,t); if(k<=0&&t<1.62){ const f=L5; G5.on=false; f.on=true; f.x=x; f.z=2.74; f.y=0; f.yaw=Math.PI/2; f.rest(); f.pose('bend',.2+t*.1); f.send(); } else LB(x,2.74,k,.2+ss(1.62,2.6,t)*1.8,1,.24); }; return 1; })()"""
CAM=dict(g5=dict(x=6,z=5.2,yaw=1.571,fov=36,y=1.10,expo=2.3),l5=dict(x=11.2,z=2.6,yaw=4.712,fov=40,y=1.25,expo=2.2)); N=dict(g5=52,l5=55); DARK=dict(g5=[37,38],l5=[8,9,18,19])
async def main():
    w=sys.argv[1]; pics=[int(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else range(N[w]); d='/home/claude/film/out/'+w+'/'; os.makedirs(d,exist_ok=True); t0=time.time()
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '8101' in q.url][0]; await pg.evaluate(JS); await pg.evaluate("o=>{ __put(o); window.__game.expo(o.expo); window.__game.fix=1; window.__acc=2; for(let k=0;k<4;k++) window.__game.draw(3+k*.01); }",CAM[w])
        for i in pics:
            await pg.evaluate("([w,t,ex])=>{ const g=window.__game; g.expo(ex); window['__'+w](t); g.forget(); window.__acc=7; g.draw(3+t); }",[w,i/16,CAM[w]['expo']]); im=await pg.screenshot(type='png'); a=cv2.imdecode(np.frombuffer(im,np.uint8),1).astype(np.float32)/255; y=a[...,0]*.12+a[...,1]*.60+a[...,2]*.28
            if i in DARK[w]: y=y*.10
            cv2.imwrite(d+'%03d.png'%i,(np.clip(y,0,1)*65535).astype(np.uint16)); 
            if i%8==0: print(w,i,round(time.time()-t0),flush=True)
asyncio.run(main())
