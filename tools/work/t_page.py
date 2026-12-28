# the clarinet behind the page: once for each of them, never for the hands, gone early when one taps, and what follows still follows. ROOT=folder t_page.py
import asyncio,sys,time
sys.path.insert(0,'/home/claude/work'); from lib import *
async def main():
    async with async_playwright() as p:
        port=serve(); b=await browser(p); c=await b.new_context(viewport={'width':360,'height':200},has_touch=True,is_mobile=True,locale='ko-KR'); pg=await c.new_page(); bad=[]; pg.on('pageerror',lambda e:bad.append('[e] '+str(e)[:400])); pg.on('console',lambda m:bad.append(m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text else None)
        await pg.add_init_script("window.__seed=5;window.__still=true;window.__sn=64;"); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function('window.__ready===true',timeout=280000)
        print(await pg.evaluate("""async()=>{ const a=window.__game.app, s=a.snd; s.wake(); await a.card.load(); await s.voices(); const P=s.page; window.__L=[]; s.page=()=>{ const t0=performance.now(), e=P(); const r={got:!!e,early:0}; window.__L.push(r); return e&&(()=>{ r.early=+((performance.now()-t0)/1000).toFixed(2); e(); }); }; return 'sound there: '+!!s.ready; }"""))
        for w in ('long','cover','crawler','guard','woman','boxer'):
            await pg.evaluate("w=>{ window.__d=0; window.__p=window.__game.app.card.show(w).then(()=>window.__d=1); }",w)
            if w!='long': await asyncio.sleep(.35 if w=='cover' else 1.1); await pg.touchscreen.tap(180,100)
            if w=='cover': await asyncio.sleep(.2); print('  a tap that is too early leaves it:',await pg.evaluate("window.__d===0&&window.__L.at(-1).early===0"))
            await pg.evaluate("()=>window.__p"); print(w,await pg.evaluate("JSON.stringify([window.__L.length,window.__L.at(-1)])"))
        n=await pg.evaluate("window.__L.length"); await pg.evaluate("()=>window.__game.app.card.hands(1)"); print('hands: more of it',await pg.evaluate("window.__L.length")-n)
        await pg.evaluate("()=>{ const a=window.__game.app; a.snd.toggle(); }"); await pg.evaluate("()=>window.__game.app.card.show('long')"); print('sound off: on is',await pg.evaluate("window.__game.app.snd.on"),'page still comes and goes')
        print('problems',bad[:6]); await b.close()
asyncio.run(main())
