# plays a little in that engine: wk2.py W H touch name what,what.. (walk catch:who card cvx photo novel games past:who)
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
        if k=='floor': # floor:1 a narrow passage, floor:2 a switchboard put on, floor:3 the shutter
            J("const g=__game,{app,G,me,M,HU}=g,n=%s; HU.none=true; app.RUN.lv=n; app.RUN.pw=0; M.setSeed(app.RUN.seed,n); app.marks.fresh(); app.fresh(); G.hold=false; G.enter(true); app.lift.doors(); if(n===2) app.power.hop(); if(n===3) app.exit.hop(); if(n===1){ const H=M.H; for(let r=3;r<9;r++) for(let i=-r;i<=r;i++) if(M.slim(i,r)){ const q=M.lane(i,r); Object.assign(me,{x:q.x,z:q.z}); me.yaw=me.ty=q.v?0:Math.PI/2; r=99; break; } app.around(Math.floor(me.x/H),Math.floor(me.z/H)); }"%who); time.sleep(5); shot('floor_'+who)
            if who=='2': J("__game.app.power.offer()?.run()"); time.sleep(6); shot('floor_2on')
            if who=='3': J("const g=__game,X=g.app.exit,q=g.app.lift.world(X.at,1.35,1.1); Object.assign(g.me,{x:q[0],z:q[1]}); X.k=.55; setInterval(()=>{ if(X.find()) X.hold=true; },30);"); time.sleep(6); shot('floor_3on'); print('shutter',J("const X=__game.app.exit; return [X.k,X.hold,X.ready,X.log.map(l=>l.join(' '))]"))
        if k=='tool': # the hammer: held up, thrown, lying there
            J("const g=__game; g.HU.none=true; g.G.hold=false; g.app.hammer.give()")
            for z in range(60):
                time.sleep(1)
                if J("return !__game.G.view||__game.G.view.t>1.1"): break
            shot('tool_held'); J("const g=__game,m=g.me; g.G.view=null; g.app.hammer.items.delete('hand'); g.app.RUN.tool={n:0,at:[m.x+Math.sin(m.yaw)*1.3,m.z-Math.cos(m.yaw)*1.3,.6],lv:g.app.RUN.lv}; m.pitch=m.tp=-.7;"); time.sleep(5); shot('tool_lies'); print('tool',J("const a=__game.app; return [JSON.stringify(a.RUN.tool),a.hammer.items.size]"))
        if k=='items': # all six, as they are held up when they are given, and in use
            J("const g=__game; g.HU.none=true; g.HU.safe=true; g.G.hold=false; g.me.yaw=g.me.ty=%s; const a=g.app; [a.letter.load?.(),a.cloth.load?.(),a.gorgon.load?.(),a.fists.load?.(),a.box.load?.(),a.hammer.load()]"%(who or '0')); time.sleep(8)
            for n in ('hammer','gorgon','burst','letter','cloth','fists'):
                J("const g=__game,a=g.app; for(const k of ['hammer','gorgon','burst','letter','cloth','fists']) a[k].drop(); g.G.view=null; a['%s'].give('boxer')"%n)
                for z in range(60):
                    time.sleep(.7)
                    if J("return !__game.G.view||__game.G.view.t>1.7"): break
                shot('it_'+n); J("const g=__game; g.G.view=null;"); time.sleep(3); J("const a=__game.app; '%s'==='fists'?a.fists.press('l'):a['%s'].use()"%(n,n)); time.sleep(1.2); shot('use_'+n); time.sleep(5); errs(n)
        if k=='past': # one of the stories: six seconds in, twenty seconds in, then stopped
            J("window.__p=null; __game.app.past.show('%s').then(v=>window.__p=[v,__game.app.past.last])"%who); time.sleep(6); shot('past_'+who); time.sleep(14); shot('past2_'+who); print(who,J("return [window.__p,__game.app.past.on,document.querySelector('#past .say').textContent,document.querySelector('#past canvas').width]"),flush=True); J("__game.app.past.stop()"); time.sleep(1.5); print(who,J("return [window.__p,document.getElementById('past').className]"),flush=True)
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
