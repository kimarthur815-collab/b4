# close to a hand of the guard, with his fingers bent more and more: handview.py out.jpg Right|Left "bends"
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
sys.path.insert(0,'/home/claude/work'); src=open('/home/claude/work/runpose.py').read(); INIT=src.split('INIT="""')[1].split('"""')[0]; STEP=src.split('STEP="""')[1].split('"""')[0]
VIEW="""([S,az,el,dist,bend])=>{ const g=window.__game,app=g.app,me=g.me,HU=app.HU,b=window.__b,f=b.f; const w=f.out(f.at(S+'Hand')), m=f.out(f.at(S+'HandMiddle1')), c=[(w[0]+m[0])/2,(w[1]+m[1])/2,(w[2]+m[2])/2]; if(bend!==null&&HU.fingers){ HU.fingers(f,S,0,bend,0); f.fk(); f.send(); } const s={x:me.x,z:me.z,yaw:me.yaw,ty:me.ty,pitch:me.pitch,tp:me.tp,eye:me.eye}; const a=b.yaw+az, h=dist*Math.cos(el), x=c[0]+Math.sin(a)*h, z=c[2]-Math.cos(a)*h, y=c[1]+dist*Math.sin(el), yaw=Math.atan2(c[0]-x,-(c[2]-z)); Object.assign(me,{x,z,yaw,ty:yaw,pitch:-el,tp:-el,eye:y}); g.fix=1; window.__acc=8; g.look(); const cam=g.cam; const st=g.app.look; g.app.eyeY=y; window.__eye=y; g.draw(app.G.t); Object.assign(me,s); return [cam.y,y]; }"""
async def main():
    out,S,B=sys.argv[1],sys.argv[2],[None if v=='-' else float(v) for v in sys.argv[3].split(',')]; R=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); print(await pg.evaluate(INIT,['guard',''])); print(await pg.evaluate(STEP,[24,0]))
        for bd in B:
            V=[]
            for az,el in((.5,.2),(1.5,.15),(-.6,.5),(0,-.2),(2.6,.5)): r=await pg.evaluate(VIEW,[S,az,el,.75,bd]); a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=93),np.uint8),1); h,w=a.shape[:2]; V.append(cv2.resize(a[int(h*.0):h,int(w*.5-h*.5):int(w*.5+h*.5)],(400,400),interpolation=cv2.INTER_AREA))
            print(r); R.append(np.hstack(V))
    v=np.vstack(R); v=np.clip(255*np.power(v/255.0,.62),0,255).astype(np.uint8); cv2.imwrite(out,v,[1,88])
asyncio.run(main())
