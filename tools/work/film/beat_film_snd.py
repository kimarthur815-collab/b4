# what is heard: his hammer, the props that give way, and later only the pipe
from seek_snd import *
kn=[game('voices',f'kn{i}') for i in range(4)]; N=np.load('/tmp/beat_n.npz')
t=Tape(5.62); a=22/16
for i,h in enumerate((.55,1.35,2.15,2.95,3.75)): t.put(wet(norm(N['bc0'],.8),GAR,.5),a+h,.62+.1*(i%2))
t.put(norm(flt(game('voices','breath'),200,2600),.10),a+.1); t.out('beat1',80,6500)
t=Tape(6.62); t.put(wet(norm(game('sounds','creak'),.6),GAR,.4),.05,.9); t.put(wet(norm(game('sounds','creak2'),.7),GAR,.4),.42,.9); r=np.random.default_rng(3); im=dec(open('/home/claude/work/beat/perc_impact2.flac','rb').read()); rum=flt(rate(norm(im),.30),20,420)
t.put(norm(rum),.25,1.0); t.put(norm(rate(rum,.8)),.85,1.1); th=game('sounds','thud'); pl=game('sounds','plate')
for k in range(34): w=.5+r.exponential(.55); t.put(wet(norm(rate(th if r.random()<.7 else pl,r.uniform(.5,1.5)),.8),GAR,.35),min(w,3.2),.62*np.exp(-max(0,w-1.0)*1.2)*r.uniform(.4,1))
g=np.random.default_rng(4).normal(size=int(3.6*SR)); g=flt(g,300,3500)*np.exp(-np.linspace(0,5,len(g))); t.put(norm(g,.22),1.35); t.put(wet(norm(game('sounds','creak'),.12),GAR,.5),3.6); t.out('beat2',35,6500,.92)
t=Tape(5.94)
for i,h in enumerate((.35,.72,1.09,2.05,2.42,3.35,3.72,4.09)): t.put(wet(norm(flt(N['ba0'],None,2600),.7),GAR,.7),h,.55)
st=ST
for i in range(9): t.put(wet(flt(st[i%7],None,900),GAR,.8),.3+i*.52,.30*np.exp(-i*.22))
m=flt(game('voices','muffle'),180,1500); t.put(wet(norm(m,.30),GAR,.6),4.45); t.out('beat3',70,5200)
