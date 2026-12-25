# gloves only for a blow: a strip of pictures and what the torch does meanwhile
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
STEP="""([n,code])=>{ const g=window.__game,app=g.app,G=app.G,HU=app.HU,F=app.fists,X=app.box,me=g.me,b=window.__b; const J=[]; for(let i=0;i<n;i++){ window.__tick(); if(i%1===0&&F.shows()) J.push(X.me.m.r.at.map((v,k)=>v-[g.cam.x,g.cam.y,g.cam.z][k])); } if(code) eval(code); let s=0; for(let i=2;i<J.length;i++) s+=Math.hypot(...J[i].map((v,k)=>v-2*J[i-1][k]+J[i-2][k])); g.fix=1; const r=g.draw(G.t); return {t:+G.t.toFixed(2),err:r.err,on:F.on,pocket:!!app.pocket,torch:app.torch(),raw:app.torch(1),left:F.left(),jolt_mm:J.length>2?+(s/(J.length-2)*1000).toFixed(2):null,who:HU.list.map(b=>b.who+' '+b.mode+' '+Math.hypot(b.x-me.x,b.z-me.z).toFixed(2)).join('|'),scene:!!HU.scene,mitts:document.body.classList.contains('mitts')}; }"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; js=open('mz.js').read(); V=[]
        for m,L in (({'torch':True,'n':3},[(20,''),(1,"F.press('r')"),(5,''),(5,''),(6,''),(8,''),(20,''),(70,'')]),({'torch':True,'n':2,'who':'guard','mode':'chase','d':4.2},[(4,''),(18,"F.press('l')"),(10,''),(12,''),(14,''),(30,''),(60,''),(120,'')]),({'torch':True,'n':1,'who':'guard','mode':'chase','d':3.0},[(8,"F.press('r')"),(14,''),(12,''),(30,''),(120,'')])):
            await pg.evaluate("m=>{ window.__m=m; }",m); await pg.evaluate(js)
            for n,c in L:
                print(await pg.evaluate(STEP,[n,c])); a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=88),np.uint8),1); V.append(cv2.resize(a,(400,225),interpolation=cv2.INTER_AREA))
            print('--')
        while len(V)%4: V.append(np.zeros_like(V[0]))
        cv2.imwrite('/tmp/gl2.jpg',np.vstack([np.hstack(V[i:i+4]) for i in range(0,len(V),4)]),[1,86])
asyncio.run(main())
