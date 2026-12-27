# plays a little in that engine: wk2.py W H touch name what,what.. (walk catch:who card cvx photo novel games)
import sys,time,json,os,base64
os.environ['PRE']=os.environ.get('PRE','')+'window.__test=true;'
sys.path.insert(0,'/home/claude/work'); import wk1; from wk1 import *
d=start(W,H+38); t=time.time(); J=d.execute_script
def shot(n): open(f'/tmp/lay/{name}_{n}.png','wb').write(base64.b64decode(d.get_screenshot_as_base64()))
def errs(w): 
    e=J('const e=__err.slice(); __err.length=0; return e'); 
    if e: print('!!',w,json.dumps(e,ensure_ascii=False)[:1600],flush=True)
try:
    d.get(f'http://127.0.0.1:{srv.server_port}/index.html')
    for k in range(120):
        time.sleep(1.5)
        if J('return window.__ready===true'): break
    print('ready',round(time.time()-t),flush=True); errs('load'); J('__game.later()'); 
    for k in range(120):
        time.sleep(1.5); s=J("const g=__game,a=g.app; return [!!g.BO.dressed,!!a.card.ready,!!a.self.ready(),!!a.novel?.ready,!!a.beat.ready,!!a.deal.ready,!!a.seek.ready,!!a.box.ready]")
        if all(s): break
    print('all there',round(time.time()-t),s,flush=True); errs('later'); shot('in'); print('gl',J('return __game.car&&document.getElementById("view").getContext("webgl2")?.getError?.()'))
    for what in sys.argv[5].split(','):
        k,_,who=what.partition(':')
        if k=='walk': J("const g=__game; g.HU.none=true; g.G.key()"); time.sleep(6); shot('walk')
        if k=='card': J("__game.app.card.show('%s')"%who); time.sleep(2.2); shot('card_'+who); time.sleep(3)
        if k=='hands': J("__game.app.card.hands(%s)"%who); time.sleep(2.4); shot('hands_'+who); time.sleep(4)
        if k=='game':
            J("const g=__game,w='%s'; g.G.hold=true; g.app.release(); g.G.bout(w,()=>{ for(const b of [...g.HU.list]) g.HU.gone(b,'t'); })"%who); q=0
            for z in range(60):
                time.sleep(1.5); q=J("return !!__game.G.quit&&!__game.G.dark")
                if q: break
            time.sleep(6); shot('game_'+who); print(who,'plays',q,J("return document.getElementById('floor').className"),flush=True); errs(who); J("__game.G.quit?.()"); time.sleep(4)
        errs(what); print(what,'done',round(time.time()-t),flush=True)
    print('sound',J("const s=__game.SND; return [!!s.ready,s.on]"),J("return [__game.stat().rate,__game.stat().W,__game.stat().H]"))
finally:
    d.quit()
