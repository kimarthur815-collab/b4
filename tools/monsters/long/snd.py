# snd.py [1 2 3] : what is heard in the three pieces of the tall one. recordings and his own voice
import sys; sys.path.insert(0,'/home/claude/film')
from seek_snd import *
import soundfile as sf
def wav(p): x,s=sf.read(p); return x if x.ndim==1 else x.mean(1)
T_='/home/claude/film/tall/'
def fade(y,a,b): y=y.copy(); n,m=int(a*SR),int(b*SR); y[:n]*=np.linspace(0,1,n); y[-m:]*=np.linspace(1,0,m); return y
lau,lau2=esc('5-242932-A-26'),esc('5-242932-B-26')
def third(DEAD=3.55,BOOT=4.875,END=7.375):
    # he says it to the end, she comes nearer and laughs; then all of it stops in the middle
    t=Tape(END); say=wav(T_+'say3.wav'); t.put(wet(norm(say,.62),GAR,.55),.0,.95)
    for k,a in enumerate((.42,.78,1.12,1.60,1.96,2.30,2.58,2.80,3.00)): t.put(wet(rate(ST[k%7],1.32+.05*rng.normal()),GAR,.5),a,.20+.02*k)
    t.put(wet(norm(cut(lau,.98,2.40,.01,.06),.55),GAR,.6),1.02,.42); t.put(wet(norm(cut(lau,2.70,3.68,.01,.05),.6),GAR,.6),2.30,.50); t.put(wet(norm(cut(lau2,.96,2.12,.01,.02),.6),GAR,.45),2.92,.62)
    en=esc('3-141240-A-44'); e=norm(cut(en,3.10,4.98,.3,.01),.9); t.put(e*np.linspace(.10,1,len(e))**1.7,DEAD-1.86); hn=norm(cut(esc('2-125520-A-43'),1.06,2.0,.004,.01),.60); t.put(wet(hn,GAR,.35)[:len(hn)],DEAD-.42)
    idle=esc('3-154758-A-44'); L=END-BOOT; y=norm(flt(np.r_[idle,idle],None,900),.17)[:int(L*SR)]; w=np.interp(np.arange(len(y))/SR,[0,.7,L-.42,L-.30,L],[0,1,1,0,0]); t.put(y*w,BOOT); t.put(wet(norm(game('sounds','click'),.35),GAR,.8),END-.42,.8); t.out('long3',mute=[(DEAD,BOOT)])
def second(A=3.0,C=1.4375,B=3.1875):
    # a child cries somewhere in the dark; long slow steps; somebody bends down. then he says his line, and she comes nearer on her toes
    E=A+C+B; b0=A+C; t=Tape(E); sob=game('voices','sob'); y=rate(sob,1.42); y=flt(y,320,5200); t.put(wet(norm(fade(y[int(.2*SR):int(2.15*SR)],.05,.35),.30),GAR,.75),.02,.85)
    for k,a in enumerate((.55,1.02,1.50)): t.put(wet(norm(flt(rate(ST[k*2%7],.74),None,1500),.7),GAR,.8),a,.55+.10*k)
    t.put(wet(norm(game('voices','cloth'),.30),GAR,.4),1.78,.55); t.put(wet(norm(flt(rate(sob,1.5)[int(3.0*SR):int(3.45*SR)],320,5200),.2),GAR,.6),2.25,.6)
    say=wav(T_+'say2.wav'); t.put(wet(norm(say,.62),GAR,.55),b0,.95)
    for k,a in enumerate((.20,.52,.82,1.10,1.38,1.66,1.92,2.14)): t.put(wet(rate(ST[k%7],1.34+.05*rng.normal()),GAR,.45),b0+a,.26)
    t.put(wet(norm(cut(lau2,2.38,3.18,.01,.10),.45),GAR,.6),b0+.74,.40); t.put(wet(norm(cut(lau,.02,.92,.02,.12),.5),GAR,.7),b0+2.42,.46); t.out('long2',lo=90)
def first(A=3.125,C=1.4375,B=2.75):
    # rain on an umbrella; after the card it falls on nothing but the street
    E=A+C+B; t=Tape(E); um,st=esc('2-117625-A-10'),esc('3-157487-A-10'); n=lambda x,L:norm(np.tile(x,2)[:int(L*SR)],.5)
    a=n(flt(um,90,7000),A+.10); t.put(fade(a,.12,.30),0,.62); a=n(flt(st,200,6000),A+.10); t.put(fade(a,.12,.30),0,.30); a=n(flt(st,250,1500),C+.2); t.put(fade(a,.25,.25),A-.05,.10)
    a=n(flt(st,160,7500),B); t.put(fade(a,.06,.5),A+C,.85); a=n(flt(np.roll(st,SR*2),60,420),B); t.put(fade(a,.06,.5),A+C,.35); t.out('long1',lo=70,hi=7500,peak=.55)
if __name__=='__main__':
    w=sys.argv[1:] or ['3']
    if '1' in w: first()
    if '2' in w: second()
    if '3' in w: third()
