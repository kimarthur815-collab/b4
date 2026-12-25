# the blinding torch in the maze: bg.py out.jpg C "n:code;;…" "{'who':[['guard',3.4,0],…]}" [W]
import re
s=open('/home/claude/work/gg.py').read()
s=s.replace("app.RUN.head=o.n?{n:o.n}:null;","app.RUN.head=null; app.RUN.beam=o.n?{n:o.n}:null; if(app.seek.on) app.seek.end();").replace("Q=app.gorgon;","Q=app.burst;").replace("return [app.gorgon.ready,app.gl.getError(),app.gorgon.left()];","return [app.gl.getError(),app.burst.left()];").replace("(b.stone?'stone '+b.stone.t.toFixed(1):b.mode)","(b.blind?'blind '+b.blind.t.toFixed(1)+(b.blind.e>0?' hears':''):b.mode)").replace("Q.seen,","app.glare?.toFixed(1),")
open('/home/claude/work/bg_.py','w').write(s)
