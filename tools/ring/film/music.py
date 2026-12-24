# an old record of a quiet piano, and the projector that runs beside it
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve,resample_poly
SR=44100; rng=np.random.default_rng(8); D='/home/claude/film/src/'
def load(f,sr=SR): r=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(sr),'-'],capture_output=True); return np.frombuffer(r.stdout,np.float32).astype(np.float64)
def flt(x,lo=None,hi=None,o=2):
    if lo: x=sosfiltfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi: x=sosfiltfilt(butter(o,hi,'low',fs=SR,output='sos'),x)
    return x
NAMES={'C':0,'D#':3,'F#':6,'A':9}; KEYS=sorted((12*(o+1)+s,f'{n}{o}') for n,s in NAMES.items() for o in range(0,9) if 21<=12*(o+1)+s<=108); C={}
def key(m,v):
    k,n=min(KEYS,key=lambda q:abs(q[0]-m)); 
    if (n,v) not in C: C[n,v]=load(D+f'audio-samples-piano-mp3-velocity{v}-1.0.5/package/audio/{n}v{v}.mp3')
    x=C[n,v]; r=2**((m-k)/12); n_=int(len(x)/r); return np.interp(np.arange(n_)*r,np.arange(len(x)),x)
def N(s): 
    p={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[s[0]]; a=s[1:]; 
    while a[0] in'#b': p+=1 if a[0]=='#' else -1; a=a[1:]
    return 12*(int(a)+1)+p
def play(notes,sec):
    """notes: (when, which, how long it is held, how loud)"""
    out=np.zeros(int((sec+4)*SR))
    for t,m,d,g in notes:
        x=key(N(m) if isinstance(m,str) else m,8 if g>.62 else 5); i=int(max(0,t+rng.normal(0,.007))*SR); n=min(len(x),int((d+.55)*SR)); y=x[:n].copy(); r=int(.5*SR); y[-r:]*=np.linspace(1,0,min(r,len(y)))**2 if len(y)>=r else 1; k=min(n,len(out)-i); out[i:i+k]+=y[:k]*g*rng.uniform(.94,1.05)
    return out[:int(sec*SR)]
def lullaby(q=.79,t0=.25):
    """Brahms, op. 49 no. 4"""
    M=[(-1,'G4',.5),(-.5,'G4',.5),(0,'Bb4',1.5),(1.5,'G4',.5),(2,'G4',1),(3,'Bb4',2),(5,'G4',.5),(5.5,'Bb4',.5),(6,'Eb5',1),(7,'D5',1.5),(8.5,'C5',.5),(9,'C5',1),(10,'Bb4',1),(11,'F4',.5),(11.5,'G4',.5),(12,'Ab4',1),(13,'F4',1),(14,'F4',.5),(14.5,'G4',.5),(15,'Ab4',2),(17,'F4',.5),(17.5,'Ab4',.5),(18,'D5',.5),(18.5,'C5',.5),(19,'Bb4',1),(20,'D5',1),(21,'Eb5',3)]
    L=[]; O=t0+q; rub=lambda b:O+q*b+.05*max(0,(b-19)/2)**2*q*3
    for b,m,d in M: L.append((rub(b),m,d*q*1.02,.74)); L.append((rub(b),N(m)-12,d*q,.30))
    for bar in range(8):
        B,H=(('Eb2',('G3','Bb3','Eb4')) if bar in(0,1,2,3,7) else ('Bb1',('Ab3','Bb3','D4'))); b=bar*3; L.append((rub(b),B,q*2.9,.50)); 
        for k in((1,2) if bar<7 else (1,)):
            for j,h in enumerate(H): L.append((rub(b+k)+j*.012,h,q*(.95 if bar<7 else 3),.24))
    return L,rub(21)+q*3
def gymno(q=.80,t0=.25):
    """Satie, 1888"""
    L=[]; r=lambda b:t0+q*b; M=[(7,'F#5',1),(8,'A5',1),(9,'G5',1),(10,'F#5',1),(11,'C#5',1),(12,'B4',1),(13,'C#5',1),(14,'D5',1),(15,'A4',3),(18,'F#4',6.5)]
    for bar in range(8):
        b=bar*3; B,H=(('G2',('B3','D4','F#4')) if bar%2==0 else ('D2',('A3','C#4','F#4'))); L.append((r(b),B,q*3.1,.50)); 
        for j,h in enumerate(H): L.append((r(b+1)+j*.010,h,q*2.1,.27))
    for b,m,d in M: L.append((r(b),m,d*q*1.05,.66))
    return L,r(24)
def record(x,seed=1,wear=1.):
    """as if it came off an old record through a horn"""
    g=np.random.default_rng(seed); n=len(x); t=np.arange(n)/SR; ir=g.normal(size=int(.9*SR))*np.exp(-np.arange(int(.9*SR))/SR*7.5); ir=flt(ir,200,3800); ir/=np.sqrt((ir**2).sum()); x=x+.22*fftconvolve(x,ir)[:n]
    # the plate does not turn evenly
    w=np.cumsum(1+.0026*np.sin(2*np.pi*1.30*t+.4)+.0016*np.sin(2*np.pi*.55*t)+.0007*flt(g.normal(size=n),None,9)*60); w=w/w[-1]*(n-1); x=np.interp(w,np.arange(n),x); x=flt(x,210,3600,3); b=butter(1,[850,1900],'band',fs=SR,output='sos'); x=x+.55*sosfilt(b,x); x/=np.abs(x).max(); x=np.tanh(x*1.7)/np.tanh(1.7)
    # what the needle finds in the groove
    c=np.zeros(n); 
    for lam,a in((13,.05),(2.2,.16),(.35,.42)):
        for p in g.uniform(0,n,g.poisson(lam*n/SR)): i=int(p); k=g.integers(8,60); m=min(k,n-i); c[i:i+m]+=a*g.exponential(.6)*g.choice([-1,1])*np.exp(-np.arange(m)/(k*.22))
    # the same scratch comes round again
    for p in np.arange(.31,n/SR,60/78): 
        if g.random()<.7: i=int(p*SR); m=min(90,n-i); c[i:i+m]+=.12*np.exp(-np.arange(m)/14.)
    c=flt(c,500,6500); h=flt(g.normal(size=n),900,7000)*.0065*(1+.35*np.sin(2*np.pi*1.30*t)); r=flt(g.normal(size=n),25,90)*.03*(1+.5*np.sin(2*np.pi*1.30*t)); return x*.62+(c*.55+h+r)*wear
def projector(sec,fps=16,seed=3):
    g=np.random.default_rng(seed); n=int(sec*SR); a=load(D+'esc/1-62849-A-38.wav'); b=load(D+'esc/1-81851-A-31.wav'); mot=load(D+'esc/1-32373-A-35.wav')
    def hits(x,ln,k=10):
        e=np.convolve(np.abs(x),np.ones(200)/200,'same'); H=[]; e=e.copy()
        for _ in range(k):
            i=int(e.argmax()); 
            if e[i]<1e-4: break
            s=max(0,i-int(.004*SR)); y=x[s:s+int(ln*SR)].copy(); y/=np.abs(y).max()+1e-9; y*=np.exp(-np.arange(len(y))/SR/(ln*.35)); H.append(y); e[max(0,i-9000):i+9000]=0
        return H
    A,B=hits(a,.05,6),hits(b,.045,8); out=np.zeros(n+SR); 
    for f in range(int(sec*fps)):
        t=f/fps; 
        for L,o,v,lo,hi in((A,.0,.62,250,5200),(B,.030,.40,500,6500),(A,.021,.22,200,2500)):
            y=L[g.integers(len(L))]; r=g.uniform(.80,.92); y=np.interp(np.arange(int(len(y)/r))*r,np.arange(len(y)),y); i=int((t+o+g.normal(0,.0012))*SR); 
            if i<0: continue
            out[i:i+len(y)]+=y*v*g.uniform(.75,1.1)
    out=flt(out[:n],180,5600); m=np.resize(mot,n); m=flt(m,60,900); m/=np.sqrt((m**2).mean()); T=np.arange(n)/SR; m*=1+.25*np.sin(2*np.pi*fps*T); ir=g.normal(size=int(.12*SR))*np.exp(-np.arange(int(.12*SR))/SR*40); ir/=np.sqrt((ir**2).sum()); out=out+.35*fftconvolve(out,ir)[:n]; return out/np.abs(out).max()*.5+m*.022
def slower(x,t0,t1,r):
    """somebody lays a finger on the plate"""
    n=len(x); t=np.arange(n)/SR; k=np.clip((t-t0)/(t1-t0),0,1); v=1-(1-r)*k*k*(3-2*k); p=np.cumsum(v)-v[0]; return np.interp(p,np.arange(n),x)*(1-.35*k)
def film(name,L,sec,start=.9,seed=1,slow=None):
    n=int(sec*SR); mu=record(play(L,sec-start),seed,wear=.45); x=np.zeros(n); i=int(start*SR); x[i:i+len(mu)]=mu[:n-i]; f=int(.05*SR); x[i:i+f]*=np.linspace(0,1,f); 
    # the needle is set down
    g=np.random.default_rng(seed+9); q=int(.10*SR); th=flt(g.normal(size=q),60,900)*np.exp(-np.arange(q)/SR*38); th/=np.abs(th).max(); j=i-int(.10*SR); x[j:j+q]+=th*.16; x[j+int(.02*SR):i+f]+=flt(g.normal(size=i+f-j-int(.02*SR)),700,5000)*.016
    if slow: x=slower(x,*slow)
    p=flt(projector(sec,seed=seed+4),120,1900); k=int(.45*SR); p[:k]*=np.linspace(0,1,k)**.5; y=x*.80+p*PROJ; e=int(.10*SR); y[-e:]*=np.linspace(1,0,e); y=y/np.sqrt((y**2).mean())*.13; y=np.tanh(y*1.15)/1.15; f_='/home/claude/film/'+name+'.wav'; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-',f_],input=y.astype(np.float32).tobytes()); subprocess.run(['ffmpeg','-v','error','-y','-i',f_,'-c:a','libmp3lame','-b:a','112k','-ar','44100','-ac','1',f_[:-4]+'.mp3']); return y
PROJ=.050 # hardly there: a little further back than the music
if __name__=='__main__':
    # which piece belongs to whom was chosen by ear (24 Dec): Chopin for the guard, Satie for the long man
    import json; from songs import chopin,gnoss; T=json.load(open('/home/claude/film/times.json')); 
    for who,f in(('guard',chopin),('long',gnoss)):
        if who not in T: continue
        t=T[who]; film(who,f(t0=.2,upto=t['sec']),t['sec'],start=.55,seed=1 if who=='guard' else 2,slow=(t['slow'],t['slow']+1.45,.26)); print(who,t)
