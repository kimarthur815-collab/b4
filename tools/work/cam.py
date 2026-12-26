# cam.py out.jpg C '[{"eye":[x,y,z],"at":[x,y,z],"fov":60,"expo":6,"js":"..."}]' [w] : pictures of the maze through a camera of one's own, in the coordinates of the maze
import asyncio,sys,json,cv2,numpy as np
from playwright.async_api import async_playwright
JS="""o=>{ const g=window.__game,app=g.app,me=g.me,M=app.M; for(const e of document.querySelectorAll('#stage > *:not(canvas), #stage ~ *')) e.style.visibility='hidden'; g.fx({hand:false,grain:false,...(o.fx||{})}); if(o.js) (new Function('g','app','me','M','o',o.js))(g,app,me,M,o);
 const e=o.eye,a=o.at,d=[a[0]-e[0],a[1]-e[1],a[2]-e[2]]; Object.assign(me,{x:e[0],z:e[2],eye:e[1],yaw:Math.atan2(d[0],-d[2]),pitch:Math.atan2(d[1],Math.hypot(d[0],d[2])),vx:0,vz:0}); me.ty=me.yaw; me.tp=me.pitch; if(o.torch!==undefined) g.torch(o.torch); g.fov=o.fov||60; g.fix=1; if(o.expo) g.expo(o.expo); g.forget(); window.__acc=o.acc||4; app.around?.(Math.floor(me.x/M.H),Math.floor(me.z/M.H)); /* all the light has to be worked out first */ const t0=performance.now(); for(let k=0;k<4000&&g.bake.left();k++) g.bake.work(40); g.fin?.(); const r=g.draw(o.t||3); r.ms=Math.round(performance.now()-t0); return [r.err,r.expo,r.ms]; }"""
async def main():
    L=json.loads(sys.argv[3]) if sys.argv[3][0]=='[' else json.load(open(sys.argv[3])); C=int(sys.argv[2]); V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); w=int(sys.argv[4]) if len(sys.argv)>4 else 640
        for o in L:
            r=await pg.evaluate(JS,o); print(o.get('name'),r,flush=True); im=await pg.screenshot(type='png'); a=cv2.imdecode(np.frombuffer(im,np.uint8),1); a=cv2.resize(a,(w,round(w*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)
            if o.get('name'): cv2.putText(a,o['name'],(8,20),0,.5,(0,0,0),3,cv2.LINE_AA); cv2.putText(a,o['name'],(8,20),0,.5,(0,255,255),1,cv2.LINE_AA)
            V.append(a)
    while len(V)%C: V.append(np.zeros_like(V[0]))
    if len(sys.argv)>5:
        for k,v in enumerate(V[:len(L)]): cv2.imwrite(f'{sys.argv[1][:-4]}_{k}.png',v)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,90])
asyncio.run(main())
