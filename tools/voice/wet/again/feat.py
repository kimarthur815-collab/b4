# what can be measured of a spoken line, numpy and ffmpeg only
import subprocess,numpy as np
R=24000; H=120; W=960 # 5 ms steps, 40 ms windows
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
def trim(x):
    h=240; e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1)); on=np.where(e>.035*e.max())[0]; return x[max(0,on[0]*h-480):min(len(x),(on[-1]+1)*h+1200)]
def pitch(x,lo=90,hi=480):
    # YIN with a path through the candidates, so that it does not jump an octave
    a,b=R//hi,R//lo; N=(len(x)-W-b)//H; T=[];C=[];E=[]
    n=2048*2
    for i in range(max(1,N)):
        w=x[i*H:i*H+W+b]; w=w-w.mean(); s=w[:W]; E.append(np.sqrt((s*s).mean()))
        r=np.fft.irfft(np.fft.rfft(w,n)*np.conj(np.fft.rfft(s,n)),n)[:b+1]; c=np.concatenate([[0],np.cumsum(w*w)]); m=c[W:W+b+1]-c[:b+1]; d=c[W]+m-2*r; d[0]=0; q=np.ones(b+1); q[1:]=d[1:]*np.arange(1,b+1)/np.maximum(np.cumsum(d[1:]),1e-9)
        z=[k for k in range(a,b) if q[k]<=q[k-1] and q[k]<q[k+1]]; z=sorted(z,key=lambda k:q[k])[:6]; P=[]
        for k in z:
            den=q[k-1]-2*q[k]+q[k+1]; k_=k+(.5*(q[k-1]-q[k+1])/den if abs(den)>1e-9 else 0); P.append((R/k_,q[k]+.0006*(k-a)))
        C.append(P)
    E=np.array(E); th=.06*np.percentile(E,97); best=[]; 
    # viterbi, state None = unvoiced
    prev=[(0.,None,None)]; back=[]
    for i,P in enumerate(C):
        st=[(None,.32 if E[i]>th else 0.)]+[(f,c+(0 if E[i]>th else 1.)) for f,c in P]; cur=[]; bk=[]
        for f,c in st:
            o=[p[0]+c+(0 if (p[1] is None and f is None) else .12 if (p[1] is None or f is None) else 1.1*abs(np.log2(f/p[1]))*2) for p in prev]; j=int(np.argmin(o)); cur.append((o[j],f,None)); bk.append(j)
        back.append((bk,[s[0] for s in st])); prev=cur
    j=int(np.argmin([p[0] for p in prev])); F=np.zeros(len(C))
    for i in range(len(C)-1,-1,-1):
        bk,s=back[i]; F[i]=s[j] or 0; j=bk[j]
    return F,E
def mel(n=26,N=1024):
    m=lambda f:2595*np.log10(1+f/700); im=lambda q:700*(10**(q/2595)-1); p=im(np.linspace(m(80),m(9000),n+2)); f=np.arange(N//2+1)*R/N; return np.array([np.clip(np.minimum((f-p[i])/(p[i+1]-p[i]),(p[i+2]-f)/(p[i+2]-p[i+1])),0,None) for i in range(n)])
M=mel(); DCT=np.array([[np.cos(np.pi*k*(j+.5)/26) for j in range(26)] for k in range(14)])
def spec(x):
    n=(len(x)-1024)//H; w=np.stack([x[i*H:i*H+1024] for i in range(max(1,n))])*np.hanning(1024); return np.abs(np.fft.rfft(w))**2
def feat(x,syl):
    x=trim(x); F,E=pitch(x); v=F>0; S=spec(x); n=min(len(F),len(S)); F,E,S,v=F[:n],E[:n],S[:n],v[:n]; loud=E>.1*np.percentile(E,97)
    st=12*np.log2(np.where(v,F,1)/200); g=st[v]; med=float(np.median(g)); q=lambda p:float(np.percentile(g,p))
    # movement inside the voice: how much it goes up and down per second
    ds=np.diff(st); ok=v[1:]&v[:-1]; k=np.ones(9)/9
    def smooth(a):
        o=a.copy(); i=0
        while i<n:
            if v[i]:
                j=i
                while j<n and v[j]: j+=1
                if j-i>9: o[i:j]=np.convolve(np.pad(a[i:j],4,'edge'),k,'valid')
                i=j
            else: i+=1
        return o
    sm=smooth(st); mv=float(np.abs(np.diff(sm))[ok].sum()/(v.sum()*H/R))
    # shake: what is left after smoothing (a living voice is never quite still)
    jit=float(np.abs(st-sm)[v].mean())
    # the end of the line
    if v.sum()<8: return dict(rate=0)
    vi=np.where(v)[0]; end=vi[vi>vi[-1]-40]; start=vi[(vi>vi[-1]-90)&(vi<=vi[-1]-40)]; fall=float(np.median(st[end])-np.median(st[start])) if len(start)>5 else 0.
    L=np.log(S@M.T+1e-9); c=(L@DCT.T)/26; f=np.arange(513)*R/1024; P=S[loud].mean(0); br=float((P*f).sum()/P.sum())
    e=20*np.log10(E[loud]+1e-6); hi=10*np.log10(P[f>4000].sum()/P.sum()); pause=float((~loud).mean())
    fl=np.diff(np.log(S[:, (f>100)&(f<6000)].reshape(n,-1)+1e-6)[::4],axis=0) # how much changes from 20 ms to the next
    # syllables: the hills of the envelope, and how unlike each other the steps between them are
    env=np.convolve(np.sqrt(S[:,(f>250)&(f<3000)].sum(1)),np.hanning(15)/7,'same'); z=[]
    for i in range(5,n-5):
        if env[i]==env[i-5:i+6].max() and env[i]>.12*env.max():
            if z and (i-z[-1])<14: continue
            z.append(i)
    gp=np.diff(z)*H/R; npvi=float(100*np.mean(np.abs(np.diff(gp))/((gp[1:]+gp[:-1])/2))) if len(gp)>1 else 0.
    return dict(sec=round(len(x)/R,2),rate=syl/(loud.sum()*H/R),med=float(200*2**(med/12)),sd=float(g.std()),rng=q(95)-q(5),mv=mv,jit=jit,fall=fall,br=br,hi=float(hi),dyn=float(e.std()),pause=pause,npvi=npvi,nz=len(z),mfcc=c[loud].mean(0)[1:].tolist(),mfsd=float(c[loud].std(0)[1:].mean()),F=F.round(1).tolist())
