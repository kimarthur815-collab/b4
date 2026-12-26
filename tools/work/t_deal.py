# the card game: halt it with the key and with the two bars, go on, leave in the middle, begin once more. t_deal.py outdir
import asyncio,sys,os,cv2,numpy as np
from playwright.async_api import async_playwright
ST="()=>{ const a=window.__game.app,G=a.G,U=a.deal; return {on:U.on,T:+U.T.toFixed(2),book:!!a.book.on,hold:G.hold,dark:!!G.dark,quit:!!G.quit,pixel:a.pixel||0,big:document.getElementById('view').className,page:!!document.getElementById('deal'),body:document.body.className,grey:a.grey,red:a.red,sag:a.sag,eye:window.__game.me.eye,bed:a.HU.list.length,plain:!a.BO.F.suit.plain}; }"
async def main():
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); bad=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:bad.append('[e] '+str(e)[:400])); pg.on('console',lambda m:bad.append('[c] '+m.text[:300]) if m.type in('error','warning') and '404' not in m.text and 'GPU stall' not in m.text else None)
        await pg.evaluate("async()=>{ const g=window.__game,a=g.app; a.RUN.ring=true; if(!a.came){ await a.beings(); a.came=true; } await g.later?.(); await a.hidden(); a.HU.quiet=true; for(const b of [...a.HU.list]) a.HU.gone(b,'x'); }")
        for _ in range(300):
            if await pg.evaluate("()=>{ const a=window.__game.app; return a.deal.ready&&a.cloth.ready; }"): break
            await asyncio.sleep(.3)
        go="()=>{ const a=window.__game.app; a.G.hold=true; a.G.bout('cover',()=>{}); }"
        await pg.evaluate(go)
        for _ in range(200):
            s=await pg.evaluate(ST)
            if s['on'] and s['T']>1.5: break
            await asyncio.sleep(.3)
        print('playing  ',s)
        await pg.keyboard.press('Escape'); await asyncio.sleep(1.2); a=await pg.evaluate(ST); await pg.screenshot(path=f'{out}/halt.png'); await asyncio.sleep(2.5); c=await pg.evaluate(ST); print('halted   ',a['book'],'stands still' if a['T']==c['T'] else f"GOES ON {a['T']} {c['T']}",c)
        await pg.keyboard.press('Escape'); await asyncio.sleep(2.5); d=await pg.evaluate(ST); print('goes on  ',d['book'],c['T'],'->',d['T'])
        e=await pg.evaluate("()=>{ const a=window.__game.app,R=a.deal.H.room(),s=a.grid.s,x=(R.w-R.r-15)*s,y=(R.t+13)*s,q=document.elementFromPoint(x,y); return [x,y,q&&(q.id||q.className||q.tagName)]; }"); print('the bars ',e); await pg.mouse.click(e[0],e[1]); await asyncio.sleep(1.2); print('         ',(await pg.evaluate(ST))['book']); await pg.keyboard.press('Escape'); await asyncio.sleep(1)
        await pg.evaluate("()=>window.__game.app.G.quit()"); await asyncio.sleep(6); print('left     ',await pg.evaluate(ST)); await pg.screenshot(path=f'{out}/left.png')
        await pg.evaluate(go)
        for _ in range(200):
            s=await pg.evaluate(ST)
            if s['on'] and s['T']>2.2: break
            await asyncio.sleep(.3)
        t=await pg.evaluate("()=>window.__game.app.deal.H.text"); print('again    ',s['on'],s['T'],t); await pg.evaluate("()=>window.__game.app.G.quit()"); await asyncio.sleep(5); print('left     ',await pg.evaluate(ST)); print('problems ',bad[:6])
asyncio.run(main())
