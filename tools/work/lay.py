# is every word and every button where it can be read and pressed, on every size of screen? lay.py [first|play|both] WxH ...   pictures: /tmp/lay/<size>_<state>.png
import asyncio,sys,os,json,time
sys.path.insert(0,'/home/claude/work'); from lib import *
CHECK=r"""name=>{ const st=document.getElementById('stage').getBoundingClientRect(), port=matchMedia('(pointer:coarse) and (orientation:portrait)').matches, out=[], seen=[]; const vis=e=>{ if(e.closest('[hidden]')) return false; for(let q=e;q&&q!==document.body;q=q.parentElement){ const s=getComputedStyle(q); if(s.display==='none'||s.visibility==='hidden'||+s.opacity<.08) return false; } return true; };
 const W=innerWidth,H=innerHeight, nm=e=>(e.id||e.dataset?.id||e.className||e.tagName)+':'+(e.textContent||'').trim().slice(0,16);
 for(const e of document.querySelectorAll('#stage *,#novel *,#reel *')){ if(!vis(e)) continue; const own=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()), btn=e.matches('button,input'); if(!own&&!btn) continue; if(e.closest('.unseen')||getComputedStyle(e).clipPath.includes('inset(50%')||e.closest('#phone p')) continue; const r=e.getBoundingClientRect(); if(r.width<1||r.height<1) continue; let clip=null; for(let q=e.parentElement;q;q=q.parentElement){ const s=getComputedStyle(q); if(/auto|scroll/.test(s.overflowY+s.overflowX)&&(q.scrollHeight>q.clientHeight+1||q.scrollWidth>q.clientWidth+1)){ clip='scrolls'; break; } if(q===document.body) break; }
   if(!clip&&(r.left<-1||r.top<-1||r.right>W+1||r.bottom>H+1)) out.push(['outside',nm(e),[r.left,r.top,r.right,r.bottom].map(Math.round).join()]); if(own&&!/auto|scroll/.test(getComputedStyle(e).overflowY)&&(port?0:e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).display!=='inline'&&e.clientWidth>0&&getComputedStyle(e).overflowX!=='visible')) out.push(['cut off',nm(e),e.scrollWidth+'>'+e.clientWidth]); if(!clip) seen.push([e,r,btn]); const f=parseFloat(getComputedStyle(e).fontSize); if(own&&f<11.5) out.push(['small letters',nm(e),f]); if(btn&&(Math.min(r.width,r.height)<26)&&!e.closest('#tabs,.pick,#set')) out.push(['small button',nm(e),Math.round(r.width)+'x'+Math.round(r.height)]); }
 for(let i=0;i<seen.length;i++) for(let j=i+1;j<seen.length;j++){ const [a,p,x]=seen[i],[b,q,y]=seen[j]; if(a.contains(b)||b.contains(a)) continue; const w=Math.min(p.right,q.right)-Math.max(p.left,q.left), h=Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top); if(w>3&&h>3){ const top=document.elementFromPoint((Math.max(p.left,q.left)+Math.min(p.right,q.right))/2,(Math.max(p.top,q.top)+Math.min(p.bottom,q.bottom))/2); const Z=e=>{ let z=0; for(let k=e;k&&k!==document.body;k=k.parentElement){ const s=getComputedStyle(k); if(s.position!=='static'&&s.zIndex!=='auto') z=+s.zIndex; } return z; }; if(Z(a)!==Z(b)) continue; out.push(['overlap',nm(a)+' / '+nm(b),Math.round(w)+'x'+Math.round(h)]); } } return out; }"""
async def main():
    os.makedirs('/tmp/lay',exist_ok=True); what=sys.argv[1]; S=[tuple(map(int,a.split('x'))) for a in sys.argv[2:]]
    async with async_playwright() as p:
        port=serve(); b=await browser(p)
        for (W,H) in S:
            touch=min(W,H)<800
            async def page(init,url=''):
                c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,has_touch=touch,is_mobile=touch,locale='ko-KR'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('  [e]',str(e)[:200])); await pg.add_init_script(init); await pg.goto(f'http://127.0.0.1:{port}/index.html{url}'); return c,pg
            async def look(pg,n,wait=500):
                await pg.wait_for_timeout(wait); r=await pg.evaluate(CHECK,n); await pg.screenshot(path=f'/tmp/lay/{W}x{H}_{n}.png',timeout=90000)
                for x in r: print(f'  {W}x{H} {n}:',' | '.join(map(str,x)))
            print(f'== {W}x{H}',flush=True)
            if what in('first','both'):
                for tag,init in (('new',"window.__seed=48213;"),('saved',"localStorage.setItem('b4-maze2',JSON.stringify({seed:48213,lv:2,t:512,n:3,d:1}));localStorage.setItem('b4-best',JSON.stringify({lv:3,outs:2,sec:734}));localStorage.setItem('b4-rival',JSON.stringify({seed:48213,sec:533}));")):
                    c,pg=await page(init); await pg.wait_for_function("document.getElementById('menu').classList.contains('on')",timeout=60000); await look(pg,tag+'_first',900)
                    for q in ['help','num','set','made']:
                        await pg.evaluate(f"document.querySelector('[data-id={q}]').click()"); await look(pg,tag+'_'+q,700)
                        if q=='help':
                            for t in ['how','foes']: await pg.evaluate(f"document.querySelector('[data-tab={t}]').click()"); await look(pg,tag+'_'+t,350)
                        if q=='num': await pg.evaluate("document.getElementById('other').click()"); await pg.evaluate("for(const d of '4821') [...document.querySelectorAll('#digits button')].find(b=>b.textContent===d).click()"); await look(pg,tag+'_pad',500)
                    await c.close()
            if what in('play','both'):
                c,pg=await page("window.__seed=5;window.__test=true;{ const p=WebGL2RenderingContext.prototype; window.__stub=()=>{ for(const k of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','blitFramebuffer','generateMipmap']) p[k]=function(){}; }; }"); await pg.wait_for_function('window.__ready===true',timeout=280000); await pg.evaluate("async()=>{ window.__stub(); const a=window.__game.app; for(let i=0;i<2400&&!(a.came&&a.BO.dressed&&!a.G.hold);i++) await new Promise(r=>setTimeout(r,50)); a.HU.quiet=true; a.HU.none=true; for(const b of [...a.HU.list]) a.HU.gone(b,'x'); }")
                J=lambda s: pg.evaluate("()=>{ const g=window.__game,a=g.app,G=a.G,$=i=>document.getElementById(i); "+s+" }")
                await J("G.say('어? 유도등이 다른 쪽을 가리켜. 오른쪽 뒤야',60); a.gear.wind=.5;"); await look(pg,'play')
                await J("a.gear.rest(); a.phone.ring({id:'blank'});"); await look(pg,'ring',1300); await J("a.phone.take();"); await look(pg,'talk',1500); await J("a.phone.deny();"); await pg.wait_for_timeout(500)
                await J("a.phone.text('안전 안내 문자','지하 4층에서 실종된 분을 찾습니다. 휴대폰을 들고 혼자 걷고 있습니다. 보신 분은 대답하지 마세요.',null,'alarm');"); await look(pg,'message',1300); await J("a.phone.hush();"); await pg.wait_for_timeout(700)
                for it,nm in (('hammer','tool'),('letter','note'),('fists','mitt')):
                    await J(f"G.mine(()=>a.{it}.give('boxer'));"); await look(pg,'found_'+nm,3300); await J("G.view&&(G.view.t=99);"); await pg.wait_for_timeout(900)
                await J("G.mine(()=>a.gorgon.give()); G.view.t=99;"); await pg.wait_for_timeout(700); await J("const b=a.HU.born('guard',a.me.x+Math.sin(a.me.yaw)*6,a.me.z-Math.cos(a.me.yaw)*6,0); b.tame=false; b.mode='look'; b.left=99; G.say('경비원이다. 저 불빛에 걸리면 안 돼',60);"); await look(pg,'item',900); await J("for(const b of [...a.HU.list]) a.HU.gone(b,'x');")
                await J("a.book.open();"); await look(pg,'halt',800)
                for q in ['help','num','set']: await pg.evaluate(f"document.querySelector('[data-id={q}]').click()"); await look(pg,'halt_'+q,600)
                await J("a.book.close();"); await pg.wait_for_timeout(500)
                await J("a.end.photo('d/../../docs/lift.jpg','제목','방금 내 뒤에서 찍은 사진이에요. 누가 찍은 걸까? 이 층에는 나밖에 없는데.');"); await look(pg,'photo',700); await J("a.end.close();")
                await J("const s=g.HERE.items.filter(t=>/^(kiri10|kiri86|milano|shvan|locker)$/.test(t.k))[0]; if(s){ for(let k=0;k<40;k++){ const q=k*.4,r=1+k*.05; a.me.x=s.x+Math.sin(q)*r; a.me.z=s.z-Math.cos(q)*r; a.me.yaw=a.me.ty=Math.atan2(s.x-a.me.x,-(s.z-a.me.z)); const f=a.hide.find(); if(f){ a.hide.enter(f); break; } } } G.say('가까이 오면 숨을 참자',60);"); await look(pg,'hide',1500); await J("a.hide.leave(true);")
                await J("const f=$('floor'); f.innerHTML='<b>…정신을 차려 보니, 또 엘리베이터 안이야</b><p>불빛에 걸리면 쫓아와. 내 손전등이 닿아도 그래. 다음엔 벽 뒤로 빠지자.</p>'; f.className='on wake text';"); await look(pg,'wake',900); await J("$('floor').className=''; $('floor').innerHTML='';")
                await J("a.dev.unlock(); a.dev.open();"); await look(pg,'dev',900); await J("a.dev.close();")
                await J("a.end.ready(); a.RUN.t=754; a.RUN.n=3; a.end.finish();"); await look(pg,'end',11500)
                await c.close()
        await b.close()
asyncio.run(main())
