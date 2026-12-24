# the hammer in the maze: hm.py -> hm_.py out.jpg C "n:code;;…" "{'who':[['guard',3.4,0],…]}" [W]
import re
s=open('/home/claude/work/gg.py').read()
s=s.replace("app.RUN.head=o.n?{n:o.n}:null;","app.RUN.head=null; app.RUN.tool=o.n?{n:o.n}:null; if(app.beat.on) app.beat.end();").replace("Q=app.gorgon;","Q=app.hammer;").replace("return [app.gorgon.ready,app.gl.getError(),app.gorgon.left()];","return [app.gl.getError(),app.hammer.left()];").replace("(b.stone?'stone '+b.stone.t.toFixed(1):b.mode)","(b.lure?'lured '+b.lure.t.toFixed(1)+' '+Math.hypot(b.x-b.lure.x,b.z-b.lure.z).toFixed(1):b.mode)").replace("Q.seen,","Q.items.size,")
open('/home/claude/work/hm_.py','w').write(s)
