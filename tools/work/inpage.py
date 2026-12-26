# inpage.py script.js '{...}' '{...}' : runs a function in the open page, once for each set of numbers, and prints what it gives back
import asyncio,sys,json,time
from playwright.async_api import async_playwright
async def main():
    s=open(sys.argv[1]).read()
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); pg.on('console',lambda m:print('[c]',m.text[:160]) if m.type in('error','warning') and '404' not in m.text and 'stall' not in m.text else None)
        for a in sys.argv[2:] or ['{}']:
            t=time.time(); r=await pg.evaluate(s,json.loads(a)); print('---',a,round(time.time()-t,1))
            if isinstance(r,dict):
                for k,v in r.items():
                    if isinstance(v,list) and v and isinstance(v[0],list): print('  ',k); [print('      ',json.dumps(x,ensure_ascii=False)) for x in v]
                    else: print('  ',k,json.dumps(v,ensure_ascii=False))
            else: print(json.dumps(r,ensure_ascii=False)[:4000])
asyncio.run(main())
