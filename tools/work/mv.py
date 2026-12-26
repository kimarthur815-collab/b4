# every movement of his game, three pictures each: mv.py out.jpg "guard:club long:sweep ..." [foe] [side] : at two thirds of the way, when it lands, and after
import asyncio,os,sys,cv2,numpy as np
from playwright.async_api import async_playwright
exec(open('/home/claude/work/dl.py').read().split('async def main')[0])
SET="""async ([A,B,mv,side])=>{ const g=window.__game,app=g.app,U=app.deal,H=U.H,D=U.debug(); for(const k of ['a','b']) if(D.S[k]) D.drop(D.S[k]); if(D.man){ app.BO.drop(D.man.f); D.set('man',null); } const G_=D.g; G_.sides.a.team.length=G_.sides.b.team.length=0; G_.sides.a.on=G_.sides.b.on=0; G_.over=null; G_.add('a',A); G_.add('b',B); H.fx=[]; H.quiet(); app.deal.px.shut=0; U.comb(true); const D2=U.debug(); let a=null,b=null; if(A!=='me'){ a=D2.born(A,'a'); a.y=0; D2.set('a',a); } b=D2.born(B,'b'); b.y=0; if(B==='man'){ b.open=9; b.h=[.55,3.55]; } else { const m=D2.born('man','seat'); m.y=0; D2.set('man',m); D2.sit(...m.h); } D2.set('b',b); H.set('a',G_.now('a'),[1,1,1]); H.set('b',G_.now('b'),[1,1,1]); D2.WIDE(); U.debug().shot.cut=true; for(let i=0;i<30;i++){ g.walk(1/60); U.step(1/60); } window.__t0=U.T; const hits=D2.D[mv].hit||[], e=side==='a'?'b':'a', ev=[{k:'move',side,m:mv},...hits.map((h,i)=>({k:'hit',side:e,d:8,hp:Math.max(1,60-i*8),i,of:hits.length,strong:mv.length%2===0}))]; if(!hits.length&&['home','breath','sleeve'].includes(mv)) ev.push({k:'heal',side,d:20,hp:60}); window.__acts=[hits,D2.D[mv]]; D2.run(D2.show(ev)); return [hits,D2.D[mv].end||D2.D[mv].back]; }"""
GO="""async to=>{ const g=window.__game,app=g.app,U=app.deal; const e=[]; try{ while(U.T-window.__t0<to){ g.walk(1/60); U.step(1/60); g.settle(1/60); g.look(); } await 0; }catch(x){ e.push(String(x.stack).slice(0,400)); } return e; }"""
async def main():
    out=sys.argv[1]; L=[x.split(':') for x in sys.argv[2].split()]; foe=sys.argv[3] if len(sys.argv)>3 else 'boxer'; side=sys.argv[4] if len(sys.argv)>4 else 'a'; V=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:400])); pg.on('console',lambda m:print('[c]',m.text[:400]) if m.type in('error','warning') else None)
        await pg.evaluate("()=>{ window.__silent=true; window.__auto=null; }"); print(await pg.evaluate(INIT,'app.pixel=248;')); await pg.evaluate("()=>{ const g=window.__game; g.walk(.016); g.app.deal.step(.016); g.look(); g.draw(g.app.G.t); }")
        for w,m,*f in L:
            fo=f[0] if f else foe; A,B=(w,fo) if side=='a' else (fo,w); hits,end=await pg.evaluate(SET,[A,B,m,side]); h=hits[0] if hits else .5; T=[h*.68,(hits[-1] if len(hits)>1 and len(hits)<3 else h)+.05,(hits[2] if len(hits)>3 else h+.30)+.05]; row=[]
            for t in T:
                e=await pg.evaluate(GO,t); s=await pg.evaluate(SEEN)
                if e or s[0] or s[1]: print(w,m,t,e,s)
                a=cv2.imdecode(np.frombuffer(await pg.screenshot(type='png'),np.uint8),1); row.append(cv2.resize(a,(480,270),interpolation=cv2.INTER_NEAREST))
            cv2.putText(row[0],f'{w} {m}',(8,262),0,.5,(40,40,220),1); V.append(np.hstack(row)); print(w,m,'ok')
    cv2.imwrite(out,np.vstack(V),[1,90])
asyncio.run(main())
