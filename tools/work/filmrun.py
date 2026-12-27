# the whole way up as a strip of pictures with everything that is on the screen: filmrun.py outdir every_sec [mode auto|off] [touch 1|0] ; the page is opened here
import asyncio,sys,os,cv2,numpy as np
sys.path.insert(0,'/home/claude/work'); from lib import *
async def main():
    D=sys.argv[1]; ev=float(sys.argv[2]); mode=sys.argv[3] if len(sys.argv)>3 else 'off'; T=(sys.argv[4] if len(sys.argv)>4 else '1')=='1'; os.makedirs(D,exist_ok=True); S=open('/home/claude/work/sim/ride.js').read()
    S=S.replace("step(); t+=dt;","step(); t+=dt; if(t>=(window.__nx||0)){ window.__nx=t+window.__every; for(let q=0;q<4000&&g.bake.left();q++) g.bake.work(40); g.fin?.(); g.fix=1; window.__acc=2; g.draw(t); const l=[...document.querySelectorAll('#say,#act')].map(e=>e.offsetParent!==null&&!e.hidden?e.textContent.trim():'').join(' | '); await window.__shot([+t.toFixed(1),app.RUN.lv,l,HU.list.map(b=>b.who+' '+b.mode+' '+Math.hypot(b.x-me.x,b.z-me.z).toFixed(0)).join()]); }")
    async with async_playwright() as p:
        port=serve(os.environ.get('ROOT','/home/claude/b4')); b=await browser(p); c=await b.new_context(viewport={'width':844,'height':390},device_scale_factor=1,has_touch=T,is_mobile=T,locale='ko-KR'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('[e]',str(e)[:400])); n=[0]; L=[]
        async def shot(i):
            f=f'{D}/{n[0]:03d}.jpg'; await pg.screenshot(path=f,type='jpeg',quality=80); L.append(i); print(n[0],i,flush=True); n[0]+=1
        await pg.expose_function('__shot',shot); await pg.add_init_script(f"window.__still=true;window.__seed={os.environ.get('SEED','48213')};window.__every={ev};"); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function('window.__ready===true',timeout=280000)
        await pg.evaluate("()=>{ document.getElementById('front')?.remove?.(); const a=window.__game.app; a.came=true; a.RUN.ring=true; }"); await pg.evaluate(f"window.__P={{mode:'{mode}',sec:{os.environ.get('SEC','420')}}}"); r=await pg.evaluate(S); print(r['out'][0]); await b.close()
    F=[cv2.resize(cv2.imread(f'{D}/{k:03d}.jpg'),(560,259),interpolation=cv2.INTER_AREA) for k in range(n[0])]
    for k,f in enumerate(F): cv2.putText(f,f'{k} {L[k][0]:.0f}s',(6,250),0,.45,(0,0,0),3,cv2.LINE_AA); cv2.putText(f,f'{k} {L[k][0]:.0f}s',(6,250),0,.45,(0,255,255),1,cv2.LINE_AA)
    for s in range(0,len(F),24):
        q=F[s:s+24]; q+= [np.zeros_like(F[0])]*((4-len(q)%4)%4); cv2.imwrite(f'{D}/sheet{s//24}.jpg',np.vstack([np.hstack(q[i:i+4]) for i in range(0,len(q),4)]),[1,85])
asyncio.run(main())
