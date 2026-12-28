# caught by her, the whole way back into the maze, with fast clocks: what comes of which answers? t_ends.py plan[,plan..] (like 1222: which answer, counted by worth: 3 best 2 middle 1 wrong) [shot prefix W H dpr touch]
import asyncio,sys,json,time
from lib import *
async def main():
    port=serve(); plans=sys.argv[1].split(','); name=sys.argv[2] if len(sys.argv)>2 else ''; W,H,D,T=(int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]),sys.argv[6]=='1') if name else (480,270,1,False)
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T,locale='ko-KR'); pg=await c.new_page(); bad=[]
        pg.on('console',lambda m: bad.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text and 'GL Driver' not in m.text and 'GPU' not in m.text else None); pg.on('pageerror',lambda e: bad.append('E '+str(e)[:600]))
        await pg.add_init_script("window.__seed=777;window.__still=true;window.__sn=64;{ const st=window.setTimeout.bind(window); window.__k=1; window.setTimeout=(f,t,...a)=>st(f,(t||0)*window.__k,...a); }"); await pg.goto(f'http://127.0.0.1:{port}/index.html'); J=lambda s,*a: pg.evaluate(s,*a)
        await pg.wait_for_function("window.__ready===true",timeout=200000); await J("async()=>{ const g=__game,a=g.app; if(!a.came){ await a.beings(); a.came=true; } await g.later?.(); await a.hidden?.(); a.HU.quiet=true; }")
        for plan in plans:
            await J("""()=>{ window.__done=0; const g=__game,a=g.app,G=a.G; window.__k=%s; G.won={}; a.RUN.note=null; a.RUN.gone={}; a.RUN.n=0; localStorage.removeItem('b4-heard'); G.hold=true; G.story_??=G.story; G.story=async w=>{ window.__story=w; return false; }; window.__story=null; G.bout('woman',()=>{}).then(()=>{ window.__done=1; }); }"""%('.25' if name else '.05')); t0=time.time(); k=0; last=''; L=[]; love=[]; shots=0
            while time.time()-t0<(100 if name else 45):
                s=await J("()=>{ const e=document.querySelector('#novel'); if(window.__done) return {done:1}; if(!e) return {}; const q=e.querySelector('.say'); return {say:q.textContent,more:e.querySelector('.more').classList.contains('on'),pick:[...e.querySelectorAll('.pick.on button')].map(b=>b.textContent),st:__game.app.novel.state(),gives:e.classList.contains('gives'),real:e.querySelector('.real.on')?1:0,full:e.querySelector('.love').classList.contains('full')}; }")
                if s.get('done'): break
                if s.get('pick') and len(s['pick'])==3:
                    v=await J("(L)=>fetch('m/novel.js').then(r=>r.text()).then(t=>L.map(x=>{ const m=t.split(\"{t:'\"+x+\"',v:\")[1]; return parseFloat(m); }))",s['pick']); o=sorted(range(3),key=lambda i:v[i]); i=o[int(plan[min(k,3)])-1]; k+=1; L.append('['+s['pick'][i]+' '+str(v[i])+']'); await J("i=>document.querySelectorAll('#novel .pick button')[i].click()",i); await asyncio.sleep(.05 if not name else .3); continue
                if s.get('more') and s['say'] and s['say']!=last:
                    last=s['say']; L.append(last); love=[s['st']['love'],s['full']]
                    if name and k==4: await asyncio.sleep(.35); shots+=1; await pg.screenshot(path=f'/tmp/lay/{name}_{shots:02d}.png',timeout=60000)
                    await J("()=>document.querySelector('#novel')?.click()")
                await asyncio.sleep(.02)
            print('PLAN',plan,'| heart',love,'|',await J("()=>JSON.stringify({done:__done,story:__story,letters:__game.app.RUN.note,won:__game.app.G.won,gone:__game.app.RUN.gone,hands:__game.app.RUN.n,hold:__game.app.G.hold,log:__game.app.G.log.slice(-3)})"),round(time.time()-t0,1),'s'); print('     ',' / '.join(L[-9:]))
        print('problems',bad[:6]); await b.close()
asyncio.run(main())
