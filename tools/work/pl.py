# whole games against him, played by itself without drawing: pl.py how_many [wit 0..1] [seconds he needs to choose] : who won, how long, what went wrong
import asyncio,os,sys
from playwright.async_api import async_playwright
exec(open('/home/claude/work/dl.py').read().split('async def main')[0])
AUTO="""([wit,hold])=>{ let w=0; const app=window.__game.app; window.__auto=(U,D)=>{ const H=U.H; if(!H.opts.length||H.answer!==undefined){ w=0; return; } w+=1/60; if(w<hold) return; w=0; if(H.mode==='pick'){ const L=H.opts.filter(o=>!o.go); H.answer=L[Math.floor(Math.random()*L.length)].v; } else { const L=H.opts.filter(o=>!o.off), help=L.find(o=>o.v==='help'), c=D.g.think('a',wit); if(H.title.includes('도울')){ const q=L.filter(o=>o.v!=='back'); H.answer=(q[Math.floor(Math.random()*q.length)]||L[0]).v; return; } if(H.title.includes('바꿀')){ H.answer=(L.find(o=>o.v.swap!==undefined)||L[0]).v; return; } if(help&&Math.random()<.18){ H.answer='help'; return; } if(L.find(o=>o.v==='swap')&&Math.random()<.05){ H.answer='swap'; return; } H.answer=(L.find(o=>o.v?.move===c.move)||L.find(o=>o.v.move)||L[0]).v; } }; }"""
RUN="""async ()=>{ const g=window.__game,app=g.app,U=app.deal; let k=0,bad=null; const dt=1/60; let peak=0; try{ while(window.__won===undefined&&k<60*420){ g.walk(dt); window.__auto(U,U.debug());{ const h_=U.H; if(h_.more&&h_.done()&&h_.since>(window.__read??.6)) h_.hop=true; }  U.step(dt); g.settle(dt); g.look(); peak=Math.max(peak,U.debug().Q.filter(Boolean).length); if(++k%40===0) await 0; } }catch(x){ bad=String(x.stack).slice(0,600); } await new Promise(r=>setTimeout(r,20)); const D=U.debug(); return [window.__won,(k/60).toFixed(1),D.g.turn+' turns','flat '+peak,D.g.sides.a.team.map(f=>f.who+f.hp).join(','),D.g.sides.b.team.map(f=>f.who+f.hp).join(','),bad]; }"""
async def main():
    n=int(sys.argv[1]); wit=float(sys.argv[2]) if len(sys.argv)>2 else .6; hold=float(sys.argv[3]) if len(sys.argv)>3 else 2.2
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:400])); pg.on('console',lambda m:print('[c]',m.text[:400]) if m.type in('error','warning') else None)
        for i in range(n):
            await pg.evaluate("a=>{ window.__silent=false; window.__met=a; }",i>0); await pg.evaluate(AUTO,[wit,hold]); r=await pg.evaluate(INIT,os.environ.get('JS','')); 
            if r[0] is not True: print(r)
            await pg.evaluate("()=>{ const g=window.__game; g.walk(.016); g.app.deal.step(.016); g.look(); g.draw(g.app.G.t); }"); print(await pg.evaluate(RUN))
asyncio.run(main())
