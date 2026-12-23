# one of the five with a scripted player: hm.py who script out ; script = list of [until, {walk:[forward,side], turn:rate, torch:bool, face:bool, away:bool}] ; pictures every PIC seconds
import sys,asyncio,http.server,threading,functools,base64,os,cv2,json,numpy as np
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.environ.get('VDIR','/home/claude/work/maze/site'))); threading.Thread(target=srv.serve_forever,daemon=True).start()
JS="""async(a)=>{ const {who,script,pic,start,dt,called}=a; localStorage.setItem('b4-mon','off'); const g=window.__game,{M,me,G,HU,BO,app,HERE}=g,H=M.H; if(!BO.dressed) await app.beings(); g.fx({}); HU.clear(); if(start) g.set({x:start[0],z:start[1],yaw:start[2],ty:start[2],pitch:start[3]||0,tp:start[3]||0}); me.run=0; me.vx=me.vz=0; app.around(Math.floor(me.x/H),Math.floor(me.z/H)); await g.relight(); for(let b=-14;b<=14;b++) for(let q=-14;q<=14;q++) app.cellAt(HERE.i+q,HERE.j+b); g.look(); G.next=0; G.stirAt=G.echoAt=G.manAt=1e9; const out=[]; HU.mode='off'; HU.next=1e9; g.look(); if(!called){ const p=HU.find(who); if(!p) return {none:1}; HU.born(who,...p); } else if(!(a.tame?HU.show(who):HU.call(who))) return {none:1}; const b=HU.list[0]; const P=[]; if(a.grab){ for(let k=0;k<12;k++){ g.look(); G.step(dt); } HU.grab(HU.list[0]); } let t=0,last=-9,n=0; const T0=performance.now(); let cost=0,worst=0;
 for(const [until,o] of script){ if(o.torch!==undefined) g.turnTorch(o.torch); if(o.say) out.push(o.say); while(t<until){ t+=dt; g.clock(3+t); const B=HU.list[0]; if(!G.hold){ if(o.face&&B){ me.ty=Math.atan2(B.x-me.x,-(B.z-me.z)); me.tp=o.pitch??-.03; } if(o.away&&B){ me.ty=Math.atan2(B.x-me.x,-(B.z-me.z))+Math.PI; } if(o.turn) me.ty+=o.turn*dt; app.stick.y=-(o.walk?.[0]||0); app.stick.x=o.walk?.[1]||0; g.walk(dt); } app.around(Math.floor(me.x/H),Math.floor(me.z/H)); g.look(); const q=performance.now(); G.step(dt); const c=performance.now()-q; cost+=c; worst=Math.max(worst,c); n++; g.settle(dt); if(B&&n%3===0) P.push([+t.toFixed(2),+me.x.toFixed(2),+me.z.toFixed(2),+B.x.toFixed(2),+B.z.toFixed(2),B.mode||'',+Math.hypot(B.x-me.x,B.z-me.z).toFixed(1),HU.shows(B)?1:0]); if(pic&&t-last>=pic){ last=t; if(g.bake.left()) await g.relight(); const r=g.draw(3+t); P.push(['pic',+t.toFixed(2),document.getElementById('view').toDataURL('image/jpeg',.9),r.err]); } if(HU.scene&&HU.scene.out) break; } if(HU.scene&&HU.scene.out) break; }
 return {P,log:HU.log,ms:+(cost/n).toFixed(2),worst:+worst.toFixed(1),say:document.getElementById('say').textContent,left:HU.list.length}; }"""
async def main():
    who,script,out=sys.argv[1],json.loads(sys.argv[2]),sys.argv[3]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']); c=await b.new_context(viewport={'width':int(os.environ.get('VW',560)),'height':int(os.environ.get('VH',270))},device_scale_factor=1); pg=await c.new_page()
        pg.on('console',lambda m: print('[c]',m.type,m.text[:900]) if m.type in('error','warning') and 'stall' not in m.text and '404' not in m.text else None); pg.on('pageerror',lambda e: print('[e]',str(e)[:900]))
        await pg.add_init_script('window.__still=true;window.__seed='+os.environ.get('SEED','5')+';window.__lv='+os.environ.get('LV','0')+';'); await pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); await pg.wait_for_function("window.__ready===true||document.getElementById('msg').textContent.includes('못했')",timeout=280000)
        r=await pg.evaluate(JS,dict(who=who,script=script,pic=float(os.environ.get('PIC','0')),start=json.loads(os.environ.get('START','null')),dt=float(os.environ.get('DT','.05')),called=os.environ.get('CALLED','')!='',grab=os.environ.get('GRAB','')!='',tame=os.environ.get('TAME','')!=''))
        if 'none' in r: print('no place found'); return
        I=[]; e=0
        for q in r['P']:
            if q[0]=='pic': i=cv2.imdecode(np.frombuffer(base64.b64decode(q[2].split(',')[1]),'u1'),1); cv2.putText(i,f'{q[1]:.1f}s',(8,20),0,.5,(80,230,255),1,cv2.LINE_AA); I.append(i); e+=q[3]
        T=[q for q in r['P'] if q[0]!='pic']; print('gl',e,'cost ms',r['ms'],'worst',r['worst'],'left',r['left'],'say',r['say']); [print('  ',x) for x in r['log'][-22:]]
        s=max(1,len(T)//24); print('t, player, it, mode, distance, in view'); [print('  ',x) for x in T[::s]]
        if I:
            n=int(os.environ.get('VC','4')); I+= [np.zeros_like(I[0])]*((-len(I))%n); cv2.imwrite(out,np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]),[1,90])
        await b.close()
asyncio.run(main())
