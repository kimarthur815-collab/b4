# saves window.__shots[...] as files: pics.py prefix
import asyncio,sys,base64
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333')
        for c in b.contexts:
            for q in c.pages:
                if ':810' in q.url:
                    S=await q.evaluate('window.__shots')
                    for k,v in S.items(): open(f'shots/{sys.argv[1]}_{k}.'+('png' if 'image/png' in v[:30] else 'jpg'),'wb').write(base64.b64decode(v.split(',')[1])); print(k)
asyncio.run(main())
