import asyncio
from lib import *
async def main():
    port=serve()
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':1200,'height':560},locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); await pg.add_init_script('window.__seed=48213;'); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function("document.getElementById('menu').classList.contains('on')",timeout=60000)
        await pg.add_style_tag(content='#go small.k{display:none}'); await pg.wait_for_timeout(2500)
        for k in range(12):
            await pg.screenshot(path='shots/title_now.png'); import cv2; i=cv2.imread('shots/title_now.png'); m=i[120:200,600:800].mean(); print(k,round(m)); 
            if m>105: break
            await pg.wait_for_timeout(700)
        cv2.imwrite('/home/claude/b4-no-exit/docs/title.jpg',i,[1,88]); await b.close()
asyncio.run(main())
