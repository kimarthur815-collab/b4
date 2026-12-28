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
