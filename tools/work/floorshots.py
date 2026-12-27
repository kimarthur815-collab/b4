# the pictures of the three upper floors, without buttons: floorshots.py folder. first: bash reopen.sh 1200 560 1 0 still "http://127.0.0.1:8101/index.html#48213"
import asyncio,sys,cv2,numpy as np
from playwright.async_api import async_playwright
sys.path.insert(0,'/home/claude/work'); import lanepic,powerpic,exitpic
async def main():
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; await pg.add_style_tag(content='.round,#halt,#wind,#say,#act,#key,#lamp{visibility:hidden!important}'); D=sys.argv[1]
        async def shot(n): q=cv2.imdecode(np.frombuffer(await pg.screenshot(type='png'),np.uint8),1); cv2.imwrite(f'{D}/{n}.jpg',q,[1,88]); print(n,q.shape)
        print(await pg.evaluate(lanepic.INIT,[1037,'woman'])); print(await pg.evaluate(lanepic.SEE,[4.4,-.06,0])); await shot('narrow')
        print(await pg.evaluate(powerpic.INIT,48213)); await pg.evaluate(powerpic.SEE,[0,.9,2.6,.16,-.06,0,1]); await shot('board'); await pg.evaluate(powerpic.SEE,[0,.15,1.2,0,-.16,5,0]); await pg.evaluate(powerpic.SEE,[0,1.6,7.5,.1,-.03,0,0]); await shot('board_on')
        print(await pg.evaluate(exitpic.INIT,48213)); await pg.evaluate(exitpic.SEE,[.32,.2,6.2,0,-.06,0,0]); await shot('shutter')
if __name__=='__main__': asyncio.run(main())
