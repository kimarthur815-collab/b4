# small sounds behind a voice, all of them worked out here: rain, somebody knocking on a pipe, the bell of the ring, a telephone, a radio between two stations
import sys; sys.path.insert(0,'/home/claude/vl'); from lib import *
def modal(L,sec,seed=1,hit=.0012): # L: (frequency, how long it rings, how loud)
    g=np.random.default_rng(seed); n=int(sec*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for f,q,a in L: x+=a*np.sin(6.28318*f*t+g.random()*6.28)*np.exp(-t/q)
    k=int(hit*SR); x[:k]*=np.linspace(0,1,k); return x.astype(np.float32)
def two(x,pan=0): a=(pan+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)],1).astype(np.float32)*1.35
def rain(sec,seed=3): # a wide soft hiss, and single drops on something that rings a little
    g=np.random.default_rng(seed); n=int(sec*SR); o=np.zeros((n,2),np.float32)
    for c in (0,1): w=g.standard_normal(n); o[:,c]=(ss.sosfilt(ss.butter(2,[420,5200],'bandpass',fs=SR,output='sos'),w)*.055+ss.sosfilt(ss.butter(2,[5200,11000],'bandpass',fs=SR,output='sos'),w)*.020)
    for _ in range(int(sec*26)):
        i=int(g.random()*(n-SR//4)); f=g.uniform(1100,4200); m=int(.05*SR); q=np.arange(m)/SR; d=np.sin(6.28318*f*(1+q*2.2)*q)*np.exp(-q/g.uniform(.004,.014))*g.uniform(.006,.030)*np.minimum(1,q/.0006); p=g.uniform(-.8,.8); o[i:i+m]+=two(d.astype(np.float32),p)
    sl=np.interp(np.arange(n)/SR,np.linspace(0,sec,max(3,int(sec/3))),1+.22*g.standard_normal(max(3,int(sec/3)))); return o*np.clip(sl,.6,1.5)[:,None].astype(np.float32)
def knock(seed=1,v=1.): # a fist with a hammer on an iron pipe, far down
    g=np.random.default_rng(seed); k=1+g.normal(0,.006); return two(modal([(212*k,.20,.8),(433*k,.34,1),(871*k,.30,.7),(1390*k,.22,.45),(2115*k,.13,.30),(3050*k,.07,.18)],1.3,seed)*.30*v,.15)
def bell(v=1.,seed=2): return two(modal([(742,1.5,1),(748.5,1.4,.7),(1496,1.0,.55),(2105,.7,.42),(2990,.42,.30),(4170,.22,.18),(5600,.10,.10)],3.2,seed,.0006)*.22*v,-.35)
def phone(sec=1.0,seed=4): # an old one: a clapper between two bells
    n=int((sec+.6)*SR); o=np.zeros(n,np.float32); g=np.random.default_rng(seed); t=0; i=0
    while t<sec:
        f=1180 if i%2 else 1395; x=modal([(f,.16,1),(f*2.71,.07,.45),(f*4.9,.03,.18)],.5,i+3,.0005)*.085*g.uniform(.85,1.1); a=int(t*SR); m=min(len(x),n-a); o[a:a+m]+=x[:m]; t+=.0365+g.normal(0,.0012); i+=1
    return two(ss.sosfilt(ss.butter(2,[500,7000],'bandpass',fs=SR,output='sos'),o).astype(np.float32),.5)
def air(sec,seed=6): # a small radio that has lost its station
    g=np.random.default_rng(seed); n=int(sec*SR); w=ss.sosfilt(ss.butter(2,[700,3300],'bandpass',fs=SR,output='sos'),g.standard_normal(n)); t=np.arange(n)/SR; k=.6+.4*np.sin(6.28*.37*t+1)+.35*np.sin(6.28*1.3*t); x=w*np.clip(k,.15,1.4)*.05
    for _ in range(int(sec*5)): i=int(g.random()*(n-600)); x[i:i+300]+=g.standard_normal(300)*np.exp(-np.arange(300)/40)*g.uniform(.05,.2)
    return two(x.astype(np.float32),.3)
def small(M): # as a radio the size of a hand plays it
    m=M.mean(1); m=ss.sosfilt(ss.butter(3,[420,3400],'bandpass',fs=SR,output='sos'),m); m=np.tanh(m*9)/9*1.5; return two(m.astype(np.float32),.3)
# ---------- what somebody has really recorded (freesound, all of it CC0; the numbers are in CREDITS.md)
import subprocess
FS='/home/claude/snd/fs/'; _r={}
def real(i,a=0.,b=None,fi=.02,fo=.08,db=-20.,st=0,lo=None,hi=None,peak_=False): # from a to b seconds, so loud (its louder half), st half tones higher
    if i not in _r: _r[i]=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',(FS+f'{i}.mp3') if str(i).isdigit() else i,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)
    x=_r[i][int(a*SR):int(b*SR) if b else None].copy()
    if st: x=bend(x,float(st))
    if lo: x=hp(x,lo)
    if hi: x=lp(x,hi)
    h=int(.02*SR); e=np.sqrt(np.array([(x[k:k+h]**2).mean() for k in range(0,max(1,len(x)-h),h)])+1e-14); q=np.abs(x).max() if peak_ else np.sqrt((np.sort(e)[len(e)//2:]**2).mean()); x*=10**(db/20)/max(q,1e-7); f=min(len(x),max(1,int(fi*SR))); x[:f]*=np.linspace(0,1,f)[:,None]**1.3; f=min(len(x),max(1,int(fo*SR))); x[-f:]*=np.linspace(1,0,f)[:,None]**1.3; return x.astype(np.float32)
_g=[]
def garage(x,wet=.5,sec=2.6,bright=None): # the room of a big garage, measured by somebody
    if not _g: r=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',FS+'724884.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy(); k=int(np.argmax(np.abs(r).max(1)>.2*np.abs(r).max())); _g.append(r[k:])
    r=_g[0][:int(sec*SR)].copy(); r[:int(.002*SR)]*=0; r*=np.linspace(1,0,len(r))[:,None]**1.5; r/=np.sqrt((r**2).sum(0).mean()); y=np.stack([ss.fftconvolve(x[:,c],r[:,c]) for c in (0,1)],1).astype(np.float32); o=np.zeros_like(y); o[:len(x)]=x; return o+(lp(y,bright) if bright else y)*wet
def over(n,x): return np.resize(x,(n,2)).copy() if len(x)<n else x[:n].copy()
def loop(x,n,f=.4): # so long, without a seam
    f=int(f*SR); 
    if len(x)>=n: return x[:n].copy()
    o=np.zeros((n+len(x),2),np.float32); k=0; w=np.linspace(0,1,f)[:,None].astype(np.float32); y=x.copy(); y[:f]*=np.sqrt(w); y[-f:]*=np.sqrt(1-w)
    while k<n: o[k:k+len(y)]+=y; k+=len(y)-f
    o[:f]/=np.maximum(np.sqrt(w),.05); return o[:n]
_gm={}
def game(f,k,**o): # a sound that the game has already
    import json,base64,os
    p=f'/tmp/gs_{f}_{k}.bin'
    if not os.path.exists(p):
        if f not in _gm: _gm[f]=json.load(open(f'/home/claude/b4/m/d/{f}.json'))
        open(p,'wb').write(base64.b64decode(_gm[f][k]))
    return real(p,**o)
