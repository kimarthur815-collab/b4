import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); s=open(sys.argv[1]).read() if sys.argv[1].endswith('.js') else sys.argv[1]; print(await pg.evaluate(s))
asyncio.run(main())
