# shoot.py out.jpg C '[shots]' : the tall one in the car park, seen through a camera of one's own. a shot: {js, eye:[x,y,z], at:[x,y,z], fov, expo, t}
import asyncio,sys,json,base64,cv2,numpy as np
from playwright.async_api import async_playwright
JS="""o=>{ const g=window.__game,app=g.app,U=app.statues,A=U.A,me=g.me; for(const e of document.querySelectorAll('#stage > *:not(canvas), #stage ~ *')) e.style.visibility='hidden'; g.fx({hand:false,grain:!!o.grain,...(o.fx||{})}); app.app=app;
 if(o.js) (new Function('g','app','U','A','me','o',o.js))(g,app,U,A,me,o);
 const rx=Math.cos(A.yaw), rz=Math.sin(A.yaw), W=q=>[A.cx+A.dx*q[0]+rx*q[2],q[1],A.cz+A.dz*q[0]+rz*q[2]]; // [away from the wall, height, to the side]
 const e=W(o.eye), a=W(o.at), d=[a[0]-e[0],a[1]-e[1],a[2]-e[2]]; Object.assign(me,{x:e[0],z:e[2],eye:e[1],yaw:Math.atan2(d[0],-d[2]),pitch:Math.atan2(d[1],Math.hypot(d[0],d[2])),vx:0,vz:0}); me.ty=me.yaw; me.tp=me.pitch;
 if(o.torch!==undefined) g.torch(o.torch); g.fov=o.fov||50; g.fix=1; g.expo(o.expo||8); g.forget(); window.__acc=o.acc||6; app.around?.(Math.floor(me.x/app.M.H),Math.floor(me.z/app.M.H)); const r=g.draw(o.t||3); return [r.err,r.expo]; }"""
async def page(p):
    b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); return pg
async def shot(pg,o):
    r=await pg.evaluate(JS,o); im=await pg.screenshot(type='png'); return cv2.imdecode(np.frombuffer(im,np.uint8),1),r
async def main():
    L=json.loads(sys.argv[3]) if sys.argv[3][0]=='[' else json.load(open(sys.argv[3])); C=int(sys.argv[2]); V=[]
    async with async_playwright() as p:
        pg=await page(p)
        for o in L:
            a,r=await shot(pg,o); print(r,flush=True); w=int(sys.argv[4]) if len(sys.argv)>4 else 640; V.append(cv2.resize(a,(w,round(w*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA))
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,90])
if __name__=='__main__': asyncio.run(main())
