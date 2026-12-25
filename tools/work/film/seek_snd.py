# what is heard in the three short pieces, and the child in the dark. all of it recordings
import numpy as np,subprocess,json,base64,os,sys
from scipy.signal import butter,sosfiltfilt,fftconvolve
SR=44100; E='/home/claude/work/seek/'; D='/home/claude/b4-no-exit/m/d/'; rng=np.random.default_rng(5)
def dec(b): r=subprocess.run(['ffmpeg','-v','error','-i','-','-f','f32le','-ac','1','-ar',str(SR),'-'],input=b,capture_output=True); return np.frombuffer(r.stdout,np.float32).astype(np.float64)
esc=lambda f:dec(open(E+f+'.wav','rb').read()); J={}
def game(f,k): J.setdefault(f,json.load(open(D+f+'.json'))); return dec(base64.b64decode(J[f][k]))
def flt(x,lo=None,hi=None,o=2):
    if lo: x=sosfiltfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi: x=sosfiltfilt(butter(o,hi,'low',fs=SR,output='sos'),x)
    return x
def cut(x,a,b,fi=.008,fo=.05): y=x[int(a*SR):int(b*SR)].copy(); n=int(fi*SR); m=int(fo*SR); y[:n]*=np.linspace(0,1,n); y[-m:]*=np.linspace(1,0,m)**1.5; return y
def rate(x,r): n=int(len(x)/r); return np.interp(np.arange(n)*r,np.arange(len(x)),x)
def norm(x,p=.9): return x/max(1e-9,np.abs(x).max())*p
def hall_(sec,damp,seed): g=np.random.default_rng(seed); n=int(sec*SR); t=np.arange(n)/SR; ir=g.normal(size=n)*np.exp(-6.9*t/sec); ir=flt(ir,120,damp); ir[:int(.012*SR)]*=np.linspace(0,1,int(.012*SR)); return ir/np.sqrt((ir**2).sum())
GAR=hall_(2.2,3200,1); COR=hall_(1.1,4200,2); 
def wet(x,ir,k): y=np.r_[x,np.zeros(len(ir))]; z=fftconvolve(x,ir)*k; y[:len(z)]+=z; return y
class Tape:
    def __init__(s,sec): s.x=np.zeros(int(sec*SR)+SR*4); s.sec=sec
    def put(s,y,t,g=1.): i=int(t*SR); n=min(len(y),len(s.x)-i); s.x[i:i+n]+=y[:n]*g; return s
    def out(s,name,lo=110,hi=5200,peak=.80,mute=()):
        x=s.x[:int(s.sec*SR)]
        for a,b in mute: i,j=int(a*SR),int(b*SR); k=int(.012*SR); w=np.ones(len(x)); w[i:j]=0; w[max(0,i-k):i]=np.linspace(1,0,k); w[j:j+k]=np.linspace(0,1,min(k,len(w)-j)); x=x*w
        x=flt(x,lo,hi); x=norm(x,peak); x[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR)); f=f'/home/claude/film/{name}.wav'; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','1','-ar',str(SR),'-i','-',f],input=x.astype(np.float32).tobytes()); subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-c:a','libmp3lame','-b:a','56k','-ac','1',D+f'film/{name}.mp3']); print(name,round(len(x)/SR,2),'s',os.path.getsize(D+f'film/{name}.mp3')//1024,'KB rms',np.sqrt((x**2).mean()).round(3))
steps=esc('1-155858-C-25'); ST=[cut(steps,a-.012,a+.17,.004,.07) for a in(.19,.765,1.325,2.355,3.455,3.985,4.51)]; ST=[norm(s,.8) for s in ST]
if __name__=='__main__':
    # 1: his little one on the big gloves; then the bench, and behind the wall a full hall
    t=Tape(7.25); crowd=game('hall','crowd'); c=flt(np.tile(crowd,4)[:int(7.25*SR)],60,380,3); env=np.interp(np.arange(len(c))/SR,[0,2.8,3.4,4.3,7.25],[.0,.0,.5,1,1]); t.put(norm(c*env,.42),0); sl=game('voices','cloth'); t.put(norm(sl,.16),.4); t.put(norm(game('voices','breath'),.13),1.0)
    for a,g in((5.62,.62),(6.12,.8)): t.put(wet(norm(flt(game('hall','block1'),None,1800),.8),COR,.25),a,g)
    t.put(wet(norm(flt(game('hall','bell1'),None,2600),.5),COR,.6),6.55,.42); t.out('seek1')
    # 2: the telephone; and he runs
    t=Tape(6.94); b=esc('3-139958-A-37'); t.put(wet(norm(cut(b,.86,3.1,.004,.4),.55),COR,.18),.0); t.put(norm(game('sounds','latch'),.5),1.28); m=flt(game('voices','muffle'),420,2600); t.put(norm(m[:int(2.3*SR)],.36),1.55)
    k=3.98; n=0
    while k<6.35: f=min(1,(k-3.9)/2.4); t.put(wet(rate(ST[n%7],1.0+.06*rng.normal()),COR,.35+.5*f),k,.95-.55*f); k+=.295+.015*rng.normal(); n+=1
    t.put(wet(norm(game('sounds','slam'),.7),COR,.5),6.38,.8); t.out('seek2')
    # 3: she runs, she laughs, a car. then nothing any more
    t=Tape(5.75); k=.06; n=0
    while k<1.55: t.put(wet(rate(ST[n%7],1.32+.05*rng.normal()),GAR,.55),k,.42); k+=.185+.012*rng.normal(); n+=1
    lau=esc('5-242932-A-26'); t.put(wet(norm(cut(lau,.98,2.3),.6),GAR,.7),.12,.55); en=esc('3-141240-A-44'); e=norm(cut(en,3.50,4.98,.2,.02),.9); t.put(e*np.linspace(.35,1,len(e))**1.5,.70); hn=norm(cut(esc('2-125520-A-43'),1.06,2.0,.004,.02),.62); t.put(wet(hn,GAR,.35)[:len(hn)],1.50)
    idle=esc('3-154758-A-44'); y=norm(flt(np.r_[idle,idle],None,900),.20)[:int(2.35*SR)]; w=np.interp(np.arange(len(y))/SR,[0,.5,2.0,2.35],[0,1,1,0]); t.put(y*w,2.75); t.put(wet(norm(game('sounds','click'),.35),GAR,.8),5.18,.8); t.out('seek3',mute=[(2.13,2.70)])
    # the child: five times, never quite the same
    a,b=esc('5-242932-A-26'),esc('5-242932-B-26'); G=dict(gig0=cut(a,.97,2.50,.01,.12),gig1=cut(a,2.70,3.68,.01,.1),gig2=cut(b,.96,2.12,.01,.1),gig3=cut(b,3.22,4.98,.01,.15),gig4=cut(b,2.38,3.18,.01,.12),gig5=cut(a,.02,.92,.01,.1)); O={}
    for k,x in G.items(): x=flt(x,180,9000); x=norm(x,.85); p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ac','1','-ar',str(SR),'-i','-','-c:a','libmp3lame','-b:a','64k','-f','mp3','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stdout; O[k]=base64.b64encode(p).decode(); print(k,round(len(x)/SR,2),len(p)//1024,'KB')
    for i in(0,2,5): x=norm(flt(rate(ST[i],1.30),140,None),.8); p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ac','1','-ar',str(SR),'-i','-','-c:a','libmp3lame','-b:a','64k','-f','mp3','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stdout; O[f'boot{(0,2,5).index(i)}']=base64.b64encode(p).decode()
    json.dump(O,open(D+'child.json','w'),separators=(',',':')); print(os.path.getsize(D+'child.json')//1024,'KB')
