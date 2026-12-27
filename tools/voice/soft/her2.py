# her voice, much frailer: a gentle speaker mixed with a young one, slow, made smaller (as from a narrower throat), trembling a little, more breath than voice. every line several times, the one a machine still understands after all that. her2.py outdir [from to]
import json,sys,re,os,numpy as np,soundfile as sf,scipy.signal as S; sys.path.insert(0,'/home/claude/tts/st'); import syn,hear as H; syn.D='/home/claude/tts/soft/model/'
sys.path.insert(0,'/home/claude/tts/soft'); from feat import feat
pure=lambda s:re.sub('[^가-힣0-9]','',s); UP=1.27; THROAT=1.115 # so much higher, and so much narrower a throat
def dist(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a):
        p=d[:]; d[0]=i+1
        for j,y in enumerate(b): d[j+1]=min(p[j+1]+1,d[j]+1,p[j]+(x!=y))
    return d[-1]
def smaller(x,r,rng):
    # everything higher by UP, throat and voice alike, and never quite steady: a slow drift, and a tremble that grows towards the end of what is said
    n=int(len(x)/UP); t=np.arange(n)/r; drift=np.interp(t,np.arange(0,t[-1]+.6,.45),rng.normal(0,.0085,len(np.arange(0,t[-1]+.6,.45)))); trem=(.0045+.0075*np.clip((t-t[-1]+.9)/.9,0,1))*np.sin(2*np.pi*(5.3*t+.35*np.sin(2*np.pi*.7*t)+rng.random())); v=UP*(1+drift+trem); pos=np.concatenate([[0],np.cumsum(v)[:-1]]); pos=pos[pos<len(x)-2]
    q=S.resample_poly(x,4,1); q=S.sosfilt(S.butter(8,r/2/UP*.96,'low',fs=r*4,output='sos'),q); return np.interp(pos*4,np.arange(len(q)),q).astype('f4')
def throat(x,r,w): # what makes it sound like a small child again is taken back: the shape of the mouth goes down by w, the pitch stays
    n,h=2048,512; f,t,X=S.stft(x,r,nperseg=n,noverlap=n-h); L=np.log(np.abs(X)+1e-6); c=np.fft.irfft(L,axis=0); q=int(.0021*r); k=np.zeros(c.shape[0]); k[:q]=1; k[1:q]=1; k[-q+1:]=1; k[q]=k[-q]=.5; E=np.fft.rfft(c*k[:,None],axis=0).real; F=np.arange(E.shape[0]); W=np.stack([np.interp(np.minimum(F*w,F[-1]),F,E[:,i]) for i in range(E.shape[1])],1); g=np.clip(W-E,-1.8,1.8); return S.istft(X*np.exp(g),r,nperseg=n,noverlap=n-h)[1][:len(x)].astype('f4')
def breath(x,r,rng): # the same mouth without the voice: noise through the shape of every moment
    n,h=1024,256; f,t,X=S.stft(x,r,nperseg=n,noverlap=n-h); M=np.abs(X); k=np.ones(17)/17; E=np.apply_along_axis(lambda c:np.convolve(c,k,'same'),0,M); N=(rng.normal(size=X.shape)+1j*rng.normal(size=X.shape))/np.sqrt(2); hp=1/(1+(800/np.maximum(f,1))**4); return S.istft(E*N*hp[:,None],r,nperseg=n,noverlap=n-h)[1]
def shelf(x,r,f0,db): b,a=S.butter(1,f0/(r/2),'high'); return x+(10**(db/20)-1)*S.lfilter(b,a,x)
def frail(x,r,rng):
    y=throat(smaller(x,r,rng),r,UP/THROAT); w=breath(y,r,rng); w=np.pad(w[:len(y)],(0,max(0,len(y)-len(w)))); y=shelf(y,r,2100,-4.5); y=y+1.40*w; b,a=S.butter(2,130/(r/2),'high'); y=S.lfilter(b,a,y)
    # what is quiet comes up: one hears her draw breath. and every loud place is held back a little
    h=int(.004*r); e=np.sqrt(np.convolve(y**2,np.hanning(int(.05*r))/np.hanning(int(.05*r)).sum(),'same')+1e-10); pk=np.percentile(e,96); g=np.clip((e/pk),1e-4,1); gain=np.where(g>.05,g**-.18,(.05**-.18)*np.clip((g/.004),0,1)**1.2*1.75); gain=np.convolve(gain,np.hanning(int(.03*r))/np.hanning(int(.03*r)).sum(),'same'); return (y*gain).astype('f4')
def edges(x,r,a=.02,b=.10):
    m=np.abs(x)>.010*np.abs(x).max()/.5; i0,i1=np.argmax(m),len(x)-np.argmax(m[::-1]); x=x[max(0,i0-int(a*r)):min(len(x),i1+int(b*r))].copy(); k=int(.012*r); x[:k]*=np.linspace(0,1,k); k=int(.09*r); x[-k:]*=np.linspace(1,0,k)**1.4; return x
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); L=json.load(open('/home/claude/tts/st/her.json')); lo,hi=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,len(L)); t=syn.load(); P=out+'/list.json'; R=json.load(open(P)) if os.path.exists(P) else {}
    for k,s in list(enumerate(L))[lo:hi]:
        p=pure(s)
        if not p: continue
        txt=re.sub('^…+','',s).replace('…','… '); lead='<sigh> ' if s.startswith('……') else '<breath> ' if s.startswith('…') or len(p)>16 else ''; best=None
        for q in range(6):
            rng=np.random.default_rng(100*k+q); x,r=syn.say(t,lead+txt,0,[.69,.71,.67,.73,.70,.75][q],20); y=edges(frail(x,r,rng),r); e=dist(p,pure(H.hear(y,r))); d=len(y)/r; rate=len(p)/d; sc=e*3+abs(rate-4.3)*.4
            if best is None or sc<best[0]: best=(sc,e,y,r,d)
            if e==0 and q>=2: break
        sf.write(f'{out}/{k:02d}.wav',best[2],best[3]); R[str(k)]=[s,best[1],round(best[4],2)]; json.dump(R,open(P,'w'),ensure_ascii=False); print('>',k,s,'err',best[1],'%.2fs'%best[4],feat(best[2],best[3]) if len(p)>8 else '',flush=True)
