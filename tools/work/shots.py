# pictures of single movements as large as the window: shots.py outdir "name=man:neck:guard:b:0.84 ..."   (who:move:foe:side:seconds)
import asyncio,os,sys,cv2,numpy as np
from playwright.async_api import async_playwright
exec(open('/home/claude/work/dl.py').read().split('async def main')[0])
_s=open('/home/claude/work/mv.py').read(); SET=_s[_s.index('SET="""')+7:_s.index('"""',_s.index('SET="""')+7)]; GO=_s[_s.index('GO="""')+6:_s.index('"""',_s.index('GO="""')+6)]
async def main():
    out=sys.argv[1]; os.makedirs(out,exist_ok=True)
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:400]))
        await pg.evaluate("()=>{ window.__silent=true; window.__auto=null; }"); print(await pg.evaluate(INIT,'app.pixel=248;')); await pg.evaluate("()=>{ const g=window.__game; g.walk(.016); g.app.deal.step(.016); g.look(); g.draw(g.app.G.t); }")
        for q in sys.argv[2].split():
            n,r=q.split('='); w,m,fo,side,t=r.split(':'); A,B=(w,fo) if side=='a' else (fo,w); print(n,await pg.evaluate(SET,[A,B,m,side]))
            for x in t.split(','):
                await pg.evaluate(GO,float(x)); s=await pg.evaluate(SEEN); await pg.screenshot(path=f'{out}/{n}_{x}.png')
asyncio.run(main())
