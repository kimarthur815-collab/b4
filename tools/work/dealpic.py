# the card game as it is seen on a phone: what stands where, with the window at the bottom. dealpic.py out.jpg "guard long,crawler guard,…"
import asyncio,os,sys,cv2,numpy as np
from playwright.async_api import async_playwright
src=open('/home/claude/work/dl.py').read().split('async def main')[0]; exec(src)
SET="""([a,b])=>{ const U=window.__game.app.deal,D=U.debug(),H=U.H; for(const k of ['a','b']) if(D.S[k]) D.drop(D.S[k]); if(D.man){ window.__game.app.BO.drop(D.man.f); D.set('man',null); } window.__auto=null; U.props=()=>{}; const N={guard:['경비원',100],long:['긴 사람',110],crawler:['기는 것',80],woman:['젖은 여자',85],boxer:['복서',110],man:['도박꾼',160]}; for(const [s,w] of [['a',a],['b',b]]){ if(!w) continue; const q=D.born(w,s); q.y=0; if(w==='man') q.open=9; D.set(s,q); H.set(s,{who:w,name:N[w][0],hp:N[w][1]*.8,max:N[w][1]},[true,true]); H.plate[s].in=1; } if(b!=='man'){ const m=D.born('man','seat'); m.y=0; D.set('man',m); } H.hand=[]; H.show=1; H.vs=null; const M=[['내리치기','센 한 방'],['비추기','눈부시게 한다'],['호루라기','상대가 움찔한다'],['버티기','다음에 덜 아프다']]; H.ask('moves',[...M.map(([n,d])=>({n,d,v:n})),{n:'돕기',v:'h',side:1},{n:'교체',v:'s',side:1}],N[a||'guard'][0]+', 뭐 할까?'); D.WIDE(); D.shot; U.debug().shot.cut=true; window.__tt=0; D.run(null); U.px.shut=0; return true; }"""
ACT="""([side,k])=>{ const U=window.__game.app.deal,D=U.debug(),H=U.H; H.take(); H.say('경비원의 내리치기!'); D.run(D.show([{k:'move',side,m:k,a:side},{k:'hit',side:side==='a'?'b':'a',hp:40,d:22}])); window.__tt=0; return 1; }"""
async def main():
    out=sys.argv[1]; L=[x.split() for x in sys.argv[2].split(',')]; V=[]
    KEY={'guard':'club','long':'sweep','crawler':'pounce','woman':'hair','boxer':'jab','man':'cards'}
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:400])); pg.on('console',lambda m:print('[c]',m.text[:300]) if m.type in('error','warning') else None)
        await pg.evaluate("()=>{ window.__silent=true; window.__met=true; window.__auto=null; }"); print(await pg.evaluate(INIT,"app.pixel=248;U.px.shut=0;"))
        for a,z in L:
            R=[]
            for what in ('stand','a','b'):
                await pg.evaluate(SET,[a,z])
                if what=='stand': r=await pg.evaluate(STEP,[.8,DT,''])
                else:
                    await pg.evaluate(STEP,[.3,DT,'']); await pg.evaluate(ACT,[what,KEY[a if what=='a' else z]]); r=await pg.evaluate(STEP,[.42,DT,''])
                e=await pg.evaluate(SEEN); q=cv2.imdecode(np.frombuffer(await pg.screenshot(type='jpeg',quality=93),np.uint8),1); h,w=q.shape[:2]; cv2.putText(q,f'{a} : {z}  {what}',(w//2-60,16),0,.5,(90,255,140),1,cv2.LINE_AA); R.append(cv2.resize(q,(BIG,round(BIG*h/w)),interpolation=cv2.INTER_AREA)); print(a,z,what,r[-1] if len(r)>5 else '',e if e[0] or e[1] else '')
            V.append(np.hstack(R))
    v=np.vstack(V); cv2.imwrite(out,np.clip(255*np.power(v/255.0,GAMMA),0,255).astype(np.uint8),[1,88])
asyncio.run(main())
