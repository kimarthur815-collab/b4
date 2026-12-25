import asyncio,sys,json
from playwright.async_api import async_playwright
src=open('/home/claude/work/rb_.py').read(); INIT=src.split('INIT="""')[1].split('"""')[0]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300],flush=True)); print(await pg.evaluate(INIT,{}),flush=True)
        for kind in sys.argv[2].split(','):
            r=await pg.evaluate("async([o,c])=>{ window.__bot=o; return await eval(c); }",[dict(who=[sys.argv[1]],kinds=[kind],n=int(sys.argv[3]),hard=int(sys.argv[4]) if len(sys.argv)>4 else 1,k=json.loads(sys.argv[5]) if len(sys.argv)>5 else {}),open('/tmp/bots.js').read()])
            for x in r: print(json.dumps(x,ensure_ascii=False),flush=True)
asyncio.run(main())
