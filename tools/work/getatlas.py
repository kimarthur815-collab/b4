import asyncio,base64,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333')
        for c in b.contexts:
            for q in c.pages:
                if '8101' in q.url: s=await q.evaluate('window.__atlas'); open(sys.argv[1],'wb').write(base64.b64decode(s.split(',')[1]))
asyncio.run(main())
