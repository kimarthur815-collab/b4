# the echo as it was and as it is, drawn as loudness over time
import numpy as np
from scipy.signal import lfilter, butter
sr=48000; rng=np.random.default_rng(3)
def tail(sec,damp,first,cut=None):
    n=int((cut or sec)*sr); t=np.arange(n)/sr; k=np.exp(-6.9*t/sec); a=np.exp(-t*damp)*.93+.03; w=rng.uniform(-1,1,n); d=np.zeros(n); lp=0
    for i in range(n):
        lp+=(w[i]-lp)*a[i]; d[i]=lp*k[i]*min(1,t[i]/.018)
    for r in range(first):
        i=int((.009+rng.random()**1.6*.10)*sr); d[i]+=(-1 if rng.random()<.5 else 1)*(1.5-r/first)
    return d
def biq_lp(f,Q):
    w=2*np.pi*f/sr; al=np.sin(w)/(2*10**(Q/20)); c=np.cos(w); b=np.array([(1-c)/2,1-c,(1-c)/2]); a=np.array([1+al,-2*c,1-al]); return b/a[0],a/a[0]
def loop(x,L,N):
    y=np.concatenate([x,np.zeros(N-len(x))]); out=y.copy()
    for d,v,f in L:
        b,a=biq_lp(f,.3); D=int(d*sr); g=y.copy(); acc=np.zeros(N); cur=y.copy()
        for r in range(int(N/D)+1):
            s=np.zeros(N); s[D:]=cur[:N-D]; cur=lfilter(b,a,s)*v; acc+=cur
        out+=acc
    return out
def env(x,w=.02):
    n=int(w*sr); m=len(x)//n; return 10*np.log10((x[:m*n].reshape(m,n)**2).mean(1)+1e-12)
def edc(x): e=np.cumsum(x[::-1]**2)[::-1]; return 10*np.log10(e/e[0]+1e-12)
if __name__=='__main__':
    N=int(3.4*sr); old=np.concatenate([tail(2.9,1.5,14),np.zeros(N)])[:N]
    for name,L in {'as written':[(.71,.080,2600),(.94,.075,2600)]}.items():
        new=loop(tail(2.9,1.5,14,1.02),L,N); a,b=env(old),env(new); 
        print(name); print('time ',' '.join(f'{t:6.2f}' for t in np.arange(.1,3.2,.15))); print('old  ',' '.join(f'{a[int(t/.02)]:6.1f}' for t in np.arange(.1,3.2,.15))); print('new  ',' '.join(f'{b[int(t/.02)]:6.1f}' for t in np.arange(.1,3.2,.15)))
        print('around .71:',' '.join(f'{v:5.1f}' for v in b[int(.64/.02):int(.92/.02)]),'\n old      :',' '.join(f'{v:5.1f}' for v in a[int(.64/.02):int(.92/.02)])); print('around .94:',' '.join(f'{v:5.1f}' for v in b[int(.90/.02):int(1.2/.02)]),'\n old      :',' '.join(f'{v:5.1f}' for v in a[int(.90/.02):int(1.2/.02)]))
        print('decay (T at -20,-40,-60 dB): old',[round(float(np.argmax(edc(old)<-q))/sr,2) for q in (10,20,30,40)],'new',[round(float(np.argmax(edc(new)<-q))/sr,2) for q in (10,20,30,40)])
