# pic.py outdir script.js name:'{json}' ... : runs the function in the open page with each set of numbers, then takes a picture of the canvas (ui=1 in the json keeps the words)
import asyncio,sys,os,cv2,json,numpy as np
from playwright.async_api import async_playwright
async def main():
    D=sys.argv[1]; os.makedirs(D,exist_ok=True); JS=open(sys.argv[2]).read()
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); pg.on('console',lambda m:print('[c]',m.text[:200]) if m.type in('error','warning') and '404' not in m.text and 'stall' not in m.text else None)
        await pg.evaluate("()=>{ if(!document.getElementById('nowords')){ const s=document.createElement('style'); s.id='nowords'; s.textContent='body.nowords #stage > *:not(canvas), body.nowords #stage ~ *{visibility:hidden!important}'; document.head.append(s); } }")
        for a in sys.argv[3:]:
            n,o=a.split(':',1); o=json.loads(o or '{}'); await pg.evaluate("v=>document.body.classList.toggle('nowords',!v)",bool(o.get('ui'))); r=await pg.evaluate(JS,o); print(n,json.dumps(r,ensure_ascii=False)[:600] if r is not None else '',flush=True); q=cv2.imdecode(np.frombuffer(await pg.screenshot(type='png'),np.uint8),1); cv2.imwrite(f'{D}/{n}.png',q)
asyncio.run(main())
