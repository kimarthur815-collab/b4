# snap.py url out W H dpr [full] [wait_ms]
import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=await b.new_page(viewport={'width':int(sys.argv[3]),'height':int(sys.argv[4])},device_scale_factor=float(sys.argv[5])); pg.on('console',lambda m: print('[c]',m.text[:300])); pg.on('pageerror',lambda e: print('[e]',str(e)[:400])); await pg.goto(sys.argv[1]); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(int(sys.argv[7]) if len(sys.argv)>7 else 500); await pg.screenshot(path=sys.argv[2],full_page=len(sys.argv)>6 and sys.argv[6]=='1'); await b.close()
asyncio.run(main())
