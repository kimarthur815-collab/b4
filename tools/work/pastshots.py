# pastshots.py who outdir sec,sec.. : single moments of a story, out of the page that reopen.sh has open, with what is said: one png each
import asyncio,sys,os
from playwright.async_api import async_playwright
async def main():
    who,out=sys.argv[1:3]; T=[float(v) for v in sys.argv[3].split(',')]; os.makedirs(out,exist_ok=True)
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300],flush=True))
        for t in T: print(t,await pg.evaluate("([w,t])=>window.__game.app.past.at(w,t)",[who,t]),flush=True); await asyncio.sleep(.9); await pg.screenshot(path=f'{out}/{t:05.2f}.png')
asyncio.run(main())
