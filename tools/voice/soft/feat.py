import numpy as np, scipy.signal as S
def feat(x,r):
    # pitch, how much of it is voice and how much is breath, how bright it is, how loud it swells
    n=int(.040*r); h=int(.010*r); f0=[];hn=[];E=[]
    for i in range(0,len(x)-n,h):
        a=x[i:i+n]*np.hanning(n); e=(a**2).mean(); E.append(e)
        if e<1e-5: continue
        c=np.correlate(a,a,'full')[n-1:]; w=np.correlate(np.hanning(n),np.hanning(n),'full')[n-1:]; c=c/np.maximum(w,1e-3*w[0])*w[0]/c[0]; lo,hi=int(r/420),int(r/120); k=lo+c[lo:hi].argmax()
        if c[k]>.55: f0.append(r/k); hn.append(10*np.log10(min(c[k],.9999)/(1-min(c[k],.9999))))
    f,P=S.welch(x,r,nperseg=2048); b=lambda a,z:P[(f>=a)&(f<z)].sum(); f0=np.array(f0); return dict(f0=round(float(np.median(f0))),lo=round(float(np.percentile(f0,10))),hi=round(float(np.percentile(f0,90))),hnr=round(float(np.median(hn)),1),tilt=round(10*np.log10(b(1500,5000)/b(80,1000)),1),h12=round(10*np.log10(b(150,330)/b(330,1000)),1),air=round(10*np.log10(b(5000,10000)/b(80,1000)),1),sec=round(len(x)/r,2))
