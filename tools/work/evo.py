# evo.py script.js '{json}' ... : runs the function in the open page, no picture
import asyncio,sys,json
from playwright.async_api import async_playwright
async def main():
    JS=open(sys.argv[1]).read()
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]
        for a in sys.argv[2:]:
            r=await pg.evaluate(JS,json.loads(a)); print(json.dumps(r,ensure_ascii=False)[:int(__import__("os").environ.get("CUT","900"))],flush=True)
asyncio.run(main())
