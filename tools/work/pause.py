# the pause button in the middle of each of the four games: does it open the menu, and does the game wait?
import asyncio,sys
sys.argv=['x','']; exec(open('/home/claude/work/flowbugs.py').read().split('async def main')[0])
async def main():
    async with async_playwright() as p:
        port=serve(); b=await browser(p); c,pg=await fresh(b,port)
        for who,k in [('long','statues'),('guard','seek'),('crawler','beat'),('boxer','box')]:
            r=await pg.evaluate("""async([who,k])=>{ const a=window.__game.app,G=a.G,W=ms=>new Promise(r=>setTimeout(r,ms)); a.RUN.dev=true; G.hold=true; G.bout(who,()=>{}); for(let i=0;i<900&&!(a[k].on&&!G.dark);i++) await W(30); await W(1800); const b=document.getElementById('halt'); b.click(); await W(250); const menu=document.getElementById('menu').className, on=a.book.on, read=G.read; const T0=a[k].T??a[k].t; await W(700); const ran=+((a[k].T??a[k].t)-T0).toFixed(2); if(a.book.on){ a.book.close(); await W(200); } const hold=G.hold; G.quit?.(); await W(2600); return {who,vis:getComputedStyle(b).visibility,menu,on,read,ranWhileOpen:ran,holdAfter:hold,end:a[k].on,holdEnd:G.hold,dark:G.dark}; }""",[who,k]); print(r,flush=True)
        await b.close()
asyncio.run(main())
