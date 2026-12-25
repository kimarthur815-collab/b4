import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333')
        for i,c in enumerate(b.contexts):
            for q in c.pages: print(i,q.url,await q.evaluate('[!!window.__game,!!window.__still,document.readyState]'))
asyncio.run(main())
