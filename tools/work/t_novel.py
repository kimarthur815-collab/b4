# the street and she: is every line of hers spoken, do the words come with the voice, do I mumble? t_novel.py secs [answers]
import asyncio,sys,json
from playwright.async_api import async_playwright
async def main():
    lim=float(sys.argv[1]); bad=[]
    async with async_playwright() as p:
        b=await p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg=[q for c in b.contexts for q in c.pages if '810' in q.url][-1]; pg.on('pageerror',lambda e:bad.append('[e] '+str(e)[:400])); pg.on('console',lambda m:bad.append('[c] '+m.text[:300]) if m.type in('error','warning') and '404' not in m.text and 'GPU' not in m.text else None)
        await pg.evaluate("""async()=>{ window.__S=[]; const P=AudioBufferSourceNode.prototype, o=P.start; if(!P.__o){ P.__o=o; P.start=function(...a){ if(this.buffer&&!this.loop&&this.buffer.duration>.3) __S.push([performance.now(),+this.buffer.duration.toFixed(2),+this.playbackRate.value.toFixed(2),a[2]??0]); return o.apply(this,a); }; } const g=window.__game,a=g.app; a.RUN.ring=true; if(!a.came){ await a.beings(); a.came=true; } await g.later?.(); await a.hidden(); a.HU.quiet=true; for(const b of [...a.HU.list]) a.HU.gone(b,'x'); a.G.hold=true; a.G.bout('woman',r=>{ window.__done=r; }); }""")
        for _ in range(200):
            if await pg.evaluate("()=>!!document.querySelector('#novel')"): break
            await asyncio.sleep(.2)
        await asyncio.sleep(1); last=''; t0=await pg.evaluate('performance.now()'); n=0; seen=0
        while True:
            s=await pg.evaluate("()=>{ const e=document.querySelector('#novel'); if(!e) return null; const p=e.querySelector('.say'); return [performance.now(),p.textContent,[...p.children].filter(c=>c.className==='on').length,e.querySelector('.who').classList.contains('on')?e.querySelector('.who').textContent:'',e.querySelector('.more').classList.contains('on'),e.querySelectorAll('.pick.on button').length,__S.length]; }")
            if not s or s[0]-t0>lim*1000: break
            if s[1]!=last and s[1]: last=s[1]; begun=s[0]; told=False
            if s[4] and not told and s[1]:
                told=True; S=(await pg.evaluate('__S'))[seen:]; seen=s[6]; v=[x for x in S if x[3]==0 and x[1]>.4]; m=[x for x in S if x[3]>0]; print(f"{(s[0]-t0)/1000:6.1f}s {s[3] or '-':4s} {s[1][:36]:38s} 글 {(s[0]-begun)/1000:4.1f}s  목소리 {[(x[1],x[2]) for x in v]}  웅얼 {len(m)}"); await pg.evaluate("()=>document.querySelector('#novel').click()")
            if s[5]: n+=1; await asyncio.sleep(.5); await pg.evaluate("k=>{ const b=document.querySelectorAll('.pick button'); b[k%b.length]?.click(); }",n)
            await asyncio.sleep(.05)
        print('problems',bad[:5]); print(await pg.evaluate("()=>[window.__done,!!document.querySelector('#novel')]"))
asyncio.run(main())
