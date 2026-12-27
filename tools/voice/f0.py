import numpy as np,soundfile as sf,sys,glob
def f0(x,r):
    n=int(.04*r); h=int(.01*r); L=[]; E=[]
    for i in range(0,len(x)-n*2,h):
        s=x[i:i+n*2]; e=np.sqrt((s**2).mean()); E.append(e); a=s[:n]-s[:n].mean(); 
        if e<.012: L.append(0); continue
        lo,hi=int(r/420),int(r/75); c=np.array([ (a*s[k:k+n]).sum()/np.sqrt((a**2).sum()*(s[k:k+n]**2).sum()+1e-9) for k in range(lo,hi,2)]); k=c.argmax(); L.append(r/(lo+2*k) if c[k]>.55 else 0)
    L=np.array(L); v=L[L>0]; return np.median(v),np.percentile(v,10),np.percentile(v,90),(L>0).mean(),np.array(E)
for f in sys.argv[1:]:
    x,r=sf.read(f,dtype='f4'); m,a,b,v,E=f0(x[::2],r//2); S=np.abs(np.fft.rfft(x*np.hanning(len(x))))**2; q=np.fft.rfftfreq(len(x),1/r); band=lambda a,b:10*np.log10(S[(q>=a)&(q<b)].sum()+1e-9); print(f.split('/')[-1],'F0 %.0f (%.0f-%.0f) voiced %.2f'%(m,a,b,v),'tilt %.1f dB'%(band(2000,8000)-band(100,1000)),'rms %.3f'%x.std())
