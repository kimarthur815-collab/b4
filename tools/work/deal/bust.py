import asyncio,base64,cv2,numpy as np,json,sys
from playwright.async_api import async_playwright
exec(open('/home/claude/work/dl.py').read().split('async def main')[0])
SHOT="""async ([who,js,w,h,dist,ey,to,fov,side])=>{ const g=window.__game,app=g.app,U=app.deal,D=U.debug(),BO=app.BO; for(const k of ['a','b']) if(D.S[k]) D.drop(D.S[k]); if(D.man){ BO.drop(D.man.f); D.set('man',null); } const q=D.born(who,'b'); q.y=0; q.open=who==='man'?9:undefined; D.set('b',q); U.hud=()=>{}; (new Function('q','D','app','U',js))(q,D,app,U); app.pixel=h; D.look(0,0,1.6,()=>[D.spot(q.u,q.v)[0],1.2,D.spot(q.u,q.v)[2]],fov,50); U.debug().shot.cut=true; for(let i=0;i<20;i++){ g.walk(1/60); U.step(1/60); g.look(); } const BN=q.bone||'Head', H0=q.f.out(q.f.at(BN)), a=D.A.yaw+side; const p=H0; const e=[p[0]-Math.sin(a)*dist,p[2]+Math.cos(a)*dist]; const c=[(e[0]-D.A.x)*D.A.dx+(e[1]-D.A.z)*D.A.dz,-(e[0]-D.A.x)*D.A.dz+(e[1]-D.A.z)*D.A.dx]; const f=()=>{ D.look(c[1],c[0],H0[1]+ey,()=>{ const h=q.f.out(q.f.at(BN)); return [h[0],h[1]+to[1],h[2]]; },fov,50); }; f(); U.debug().shot.cut=true; for(let i=0;i<40;i++){ g.walk(1/60); U.step(1/60); g.settle(1/60); g.look(); } g.look(); const cv=document.getElementById('view'); g.fix=1; const out=[]; for(const hit of [0,1]){ U.px.alone=hit; window.__acc=8; g.look(); const r=g.draw(app.G.t); if(r.err) return [r.err]; out.push(cv.toDataURL('image/png')); } U.px.alone=0; return out; }"""
async def main():
    J=json.load(open(sys.argv[1])); out=sys.argv[2]; V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:400])); pg.on('console',lambda m:print('[c]',m.text[:400]) if m.type in('error','warning') else None)
        print(await pg.evaluate(INIT,'app.red=1;'))
        for k,o in J.items():
            r=await pg.evaluate(SHOT,[o['who'],o.get('js',''),0,o['h'],o['dist'],o['eye'],o['to'],o.get('fov',40),o.get('side',0)])
            if len(r)<2: print(k,r); continue
            a,m=[cv2.imdecode(np.frombuffer(base64.b64decode(x.split(',')[1]),np.uint8),1) for x in r]
            cv2.imwrite(f'{out}/{k}.png',a); cv2.imwrite(f'{out}/{k}_m.png',m); print(k,a.shape); w=a.shape[1]; c=a[:,w//2-60:w//2+60]; V.append(cv2.resize(c,None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST))
    H=max(v.shape[0] for v in V); V=[np.vstack([v,np.zeros((H-v.shape[0],v.shape[1],3),np.uint8)]) for v in V]; cv2.imwrite(f'{out}/all.png',np.hstack(V))
asyncio.run(main())
