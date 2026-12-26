# stage.py [x z] : begins the red-light game and leaves it standing, so that pictures can be taken of it. prints where it stands
import asyncio,sys,json
from playwright.async_api import async_playwright
INIT=open('/home/claude/work/st.py').read().split('INIT="""')[1].split('"""')[0]
async def main():
    o={'x':float(sys.argv[1]),'z':float(sys.argv[2])} if len(sys.argv)>2 else {}
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); print(await pg.evaluate(INIT,o))
        print(await pg.evaluate("()=>{ const g=window.__game,app=g.app; app.veil(1); return [app.M.H,app.RUN.lv,Object.keys(app.M).slice(0,80)]; }"))
asyncio.run(main())
