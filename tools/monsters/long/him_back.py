# him_back.py [test] : him from behind, bending down to somebody who is much smaller, one arm up with the umbrella -> him.npz (pictures, covers, where the neck is)
import asyncio,sys,json,cv2,numpy as np
from playwright.async_api import async_playwright
import shoot,own
src=open('/home/claude/film/tall/film3.py').read(); exec(src[src.index('def solid'):src.index('async def take')]); W,H=1280,960
L=float(sys.argv[2]) if len(sys.argv)>2 else 1.; LAMP="const p=__W(o.lamp); g.car.lamp(p[0],p[1],p[2],o.pw,[1,1,1]); app.night.set(me.x,me.z,0,true); if(window.__g) __g.on=false;"
async def main():
    ks=[0,.5,1] if 'test' in sys.argv else np.linspace(0,1,9); Y=[];A=[]
    async with async_playwright() as p:
        pg=await own.page(p); cam=dict(eye=[5.6,1.70,0],at=[2.2,1.86,0],fov=17)
        async def take(js,pw,ex): return (await shoot.shot(pg,dict(js=js+LAMP,lamp=[5.4,2.5,-1.6],pw=pw,expo=ex,acc=4,**cam)))[0]
        for k in ks:
            him=dict(p=[2.2,0,0],to=[0,0,0],ph=.8,side=-(.08+.24*float(k)),spine=.10+.10*float(k),left=[1.72,1.92-.12*float(k),-.16],right=[2.28,1.22,.46],k=1); js='__free('+json.dumps(him)+');'
            F,G,F0,G0=await take(js,3,5),await take('U.f.on=false;',3,5),await take(js,0,4.5),await take('U.f.on=false;',0,4.5); M=solid(np.maximum(matte(F,G),matte(F0,G0)),500); M=cv2.GaussianBlur(cv2.erode(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))),(0,0),.9); f=F.astype(np.float32)/255; Y.append(f[...,0]*.12+f[...,1]*.58+f[...,2]*.30); A.append(M)
    if 'test' in sys.argv: cv2.imwrite('/home/claude/out/hb.jpg',np.hstack([cv2.resize(((y*a+.45*(1-a))*255).clip(0,255).astype(np.uint8),(640,480),interpolation=cv2.INTER_AREA) for y,a in zip(Y,A)]),[1,90])
    else: np.savez_compressed('/home/claude/film/tall/him.npz',y=np.array(Y,np.float32),a=np.array(A,np.float32),s=1.,piv=(640,480))
asyncio.run(main())
