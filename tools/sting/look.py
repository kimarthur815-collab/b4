import sys; sys.path.insert(0,'/home/claude/vl'); from lib import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
N=sys.argv[2:]; fig,ax=plt.subplots(len(N),2,figsize=(15,2.7*len(N)),gridspec_kw={'width_ratios':[3,1.4]},squeeze=False)
for i,n in enumerate(N):
    x,r=sf.read(f'/home/claude/vl/out/{n}.wav',always_2d=True); m=x.mean(1); f,t,S=ss.spectrogram(m,r,nperseg=2048,noverlap=1792); ax[i][0].pcolormesh(t,f,10*np.log10(S+1e-10),vmin=-95,vmax=-35,cmap='magma'); ax[i][0].set_ylim(0,9000); ax[i][0].set_title(n,loc='left',fontsize=9); ax[i][1].plot(np.arange(len(m))/r,m,lw=.4); ax[i][1].set_ylim(-1,1)
    e=np.abs(m); a=np.argmax(e>e.max()*.6)/r; P=np.abs(np.fft.rfft(m[:int(.8*r)]*np.hanning(int(.8*r)) if len(m)>.8*r else m))**2; F=np.fft.rfftfreq(int(.8*r) if len(m)>.8*r else len(m),1/r); print(n,'attack to 60%%: %.0f ms'%(a*1000),'centroid %.0f Hz'%((P*F).sum()/P.sum()),'rms first .8 s %.3f'%np.sqrt((m[:int(.8*r)]**2).mean()),'above 1 kHz %.0f%%'%(100*P[F>1000].sum()/P.sum()),'clipped',int((np.abs(x)>.985).sum()),'rms .1-.4 / .5-.8 / 1-1.5 / 2-2.5: '+' '.join('%.3f'%np.sqrt((m[int(p*r):int(q*r)]**2).mean()) for p,q in ((.02,.2),(.35,.55),(.9,1.4),(2,2.5)) if len(m)>q*r))
plt.tight_layout(); plt.savefig(sys.argv[1],dpi=70)
