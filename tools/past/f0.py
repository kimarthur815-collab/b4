import sys,numpy as np,soundfile as sf
def f0(x,r,lo=60,hi=330): # median pitch, how much of the sound has one, how clear it is
    n=int(.05*r); h=int(.0125*r); P=[]; C=[]; T=0; e0=np.sqrt(np.percentile([(x[i:i+n]**2).mean() for i in range(0,len(x)-n,h)],95))
    for i in range(0,len(x)-n,h):
        w=x[i:i+n]-x[i:i+n].mean(); e=np.sqrt((w**2).mean())
        if e<.10*e0: continue
        T+=1; w=w*np.hanning(n); F=np.fft.rfft(w,2*n); a=np.fft.irfft(np.abs(F)**2)[:n]; z=np.hanning(n); b=np.fft.irfft(np.abs(np.fft.rfft(z,2*n))**2)[:n]; a=a/a[0]/np.maximum(b/b[0],.05); s=a[int(r/hi):int(r/lo)]; k=np.argmax(s); 
        if s[k]>.55:
            q=np.where(s>.88*s[k])[0][0]; j=q
            while j+1<len(s) and s[j+1]>s[j]: j+=1
            P.append(r/(int(r/hi)+j)); C.append(s[j])
    return (round(float(np.median(P)),1) if P else 0,round(len(P)/max(1,T),2),round(float(np.median(C)),2) if C else 0,round(float(np.percentile(P,10)),0) if P else 0,round(float(np.percentile(P,90)),0) if P else 0)
if __name__=='__main__':
    for f in sys.argv[1:]: x,r=sf.read(f,dtype='f4'); x=x if x.ndim==1 else x.mean(1); print(f.split('/')[-1],round(len(x)/r,2),'s f0 %s voiced %s clear %s range %s-%s'%f0(x,r))
