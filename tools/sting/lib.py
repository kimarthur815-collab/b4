import numpy as np, soundfile as sf, scipy.signal as ss, os
R='/home/claude/vl/vsco/'; SR=44100
def load(p,mono=False):
    x,r=sf.read(R+p,always_2d=True); x=x[:,:2].astype(np.float32)
    if x.shape[1]==1: x=np.repeat(x,2,1)
    if r!=SR: x=ss.resample_poly(x,SR,r,axis=0).astype(np.float32)
    return x.mean(1,keepdims=True).repeat(2,1) if mono else x
def onset(x,db=-34,pre=.004):
    e=np.abs(x).max(1); w=int(.003*SR); e=np.convolve(e,np.ones(w)/w,'same'); k=np.argmax(e>e.max()*10**(db/20)); return x[max(0,k-int(pre*SR)):]
def f0(x,lo=100,hi=4500):
    n=min(len(x),SR); s=x[int(.12*SR):int(.12*SR)+n].mean(1); s=s*np.hanning(len(s)); F=np.abs(np.fft.rfft(s,8*len(s))); f=np.fft.rfftfreq(8*len(s),1/SR); H=F.copy()
    for h in (2,3): m=len(F)//h; H[:m]*=np.maximum(1e-9,F[::h][:m])**.5
    m=(f>lo)&(f<hi); return f[m][np.argmax(H[m])]
def bend(x,st):  # varispeed: st in half tones, a number or a curve over the length of what comes out
    if np.isscalar(st): r=2**(st/12); n=int(len(x)/r); pos=np.arange(n)*r
    else: r=2**(np.asarray(st)/12); pos=np.concatenate([[0],np.cumsum(r)[:-1]])
    pos=pos[pos<len(x)-1.001]; i=pos.astype(int); f=(pos-i)[:,None].astype(np.float32); return x[i]*(1-f)+x[i+1]*f
def env(n,pts):  # seconds, value
    t=np.arange(n)/SR; return np.interp(t,[p[0] for p in pts],[p[1] for p in pts]).astype(np.float32)[:,None]
def fit(x,n): return x[:n] if len(x)>=n else np.vstack([x,np.zeros((n-len(x),2),np.float32)])
def put(M,x,t,g=1,pan=0):
    i=int(t*SR); n=min(len(x),len(M)-i)
    if n<=0: return
    l=np.cos((pan+1)*np.pi/4)*1.414; r=np.sin((pan+1)*np.pi/4)*1.414; M[i:i+n]+=x[:n]*np.array([l,r],np.float32)*g
def hp(x,f,o=2): return ss.sosfilt(ss.butter(o,f,'highpass',fs=SR,output='sos'),x,axis=0).astype(np.float32)
def lp(x,f,o=2): return ss.sosfilt(ss.butter(o,f,'lowpass',fs=SR,output='sos'),x,axis=0).astype(np.float32)
def peak(x,f,g,q=1):
    a=10**(g/40); w=2*np.pi*f/SR; al=np.sin(w)/(2*q); b=[1+al*a,-2*np.cos(w),1-al*a]; c=[1+al/a,-2*np.cos(w),1-al/a]; return ss.lfilter(np.array(b)/c[0],np.array(c)/c[0],x,axis=0).astype(np.float32)
_ir={}
def hall(x,sec=1.9,wet=.3,seed=3,pre=.012,bright=5200):  # bare concrete: early slaps, a dense tail that loses its top first
    k=(sec,seed,pre,bright)
    if k not in _ir:
        g=np.random.default_rng(seed); n=int(sec*SR); t=np.arange(n)/SR; ir=np.zeros((n,2),np.float32)
        for lo,hi,d in ((120,500,1.0),(500,1400,1.05),(1400,3200,.86),(3200,6500,.58),(6500,12000,.34)):
            w=g.standard_normal((n,2)); w=ss.sosfiltfilt(ss.butter(2,[lo,hi],'bandpass',fs=SR,output='sos'),w,axis=0); w/=np.sqrt((w**2).mean()); ir+=(w*np.exp(-6.9*t/(sec*d))[:,None]).astype(np.float32)*(1 if hi<bright*1.4 else .6)
        ir*=np.minimum(1,t/.030)[:,None]
        for _ in range(16): i=int((.007+g.random()**1.5*.085)*SR); ir[i:i+2]+=g.choice([-1,1])*(g.random(2)*.6+.5)*7*np.exp(-i/SR*12)
        ir/=np.sqrt((ir**2).sum(0).mean()); _ir[k]=ir
    ir=_ir[k]; p=int(pre*SR); y=np.stack([ss.fftconvolve(x[:,c],ir[:,c]) for c in (0,1)],1).astype(np.float32); o=np.zeros((len(x)+p+len(ir),2),np.float32); o[:len(x)]+=x; o[p:p+len(y)]+=y[:len(o)-p]*wet; return o
def lim(x,c=.89,drive=1.0):  # a soft roof
    x=x*drive; w=int(.004*SR); e=np.abs(x).max(1); e=ss.maximum_filter1d(e,w) if hasattr(ss,'maximum_filter1d') else __import__('scipy.ndimage',fromlist=['x']).maximum_filter1d(e,w); g=np.minimum(1,c/np.maximum(e,1e-9)); g=np.convolve(g,np.hanning(w)/np.hanning(w).sum(),'same'); return (x*g[:,None]).astype(np.float32)
def save(x,name,br='96k',rate=44100,ch=2):
    os.makedirs('/home/claude/vl/out',exist_ok=True); w=f'/home/claude/vl/out/{name}.wav'; m=f'/home/claude/vl/out/{name}.mp3'; sf.write(w,x if ch==2 else x.mean(1),SR,subtype='PCM_16'); __import__('subprocess').run(['ffmpeg','-v','error','-y','-i',w,'-ar',str(rate),'-ac',str(ch),'-b:a',br,m],check=True); return os.path.getsize(m)
