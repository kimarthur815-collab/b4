# nat.py outdir script.js name:'{json}' ... : like pic.py, but takes the picture from the canvas itself, every point of it
import asyncio,sys,os,cv2,json,base64,numpy as np
from playwright.async_api import async_playwright
async def main():
    D=sys.argv[1]; os.makedirs(D,exist_ok=True); JS=open(sys.argv[2]).read()
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300]))
        for a in sys.argv[3:]:
            n,o=a.split(':',1); o=json.loads(o or '{}'); r,d=await pg.evaluate("async o=>{ const r=await ("+JS+")(o); return [r,document.getElementById('view').toDataURL('image/png')]; }",o); q=cv2.imdecode(np.frombuffer(base64.b64decode(d.split(',')[1]),np.uint8),1); print(n,json.dumps(r,ensure_ascii=False)[:200],q.shape,flush=True); cv2.imwrite(f'{D}/{n}.png',q)
asyncio.run(main())
