# her voice and my mumbling for the visual novel -> m/d/novel/voice.json
import json,base64,subprocess,numpy as np,soundfile as sf,scipy.signal as S,sys,os
D='/home/claude/tts/her4/'; L=json.load(open(D+'list.json')); rng=np.random.default_rng(4); OUT={}
def whisper(x,r): # the same mouth without the voice: noise through the shape of every moment
    n,h=1024,256; f,t,X=S.stft(x,r,nperseg=n,noverlap=n-h); M=np.abs(X); k=np.ones(15)/15; E=np.apply_along_axis(lambda c:np.convolve(c,k,'same'),0,M); N=(rng.normal(size=X.shape)+1j*rng.normal(size=X.shape))/np.sqrt(2); hp=1/(1+(700/np.maximum(f,1))**4); return S.istft(E*N*hp[:,None],r,nperseg=n,noverlap=n-h)[1]
def fit(x,r,db=-17.5):
    b=x[:len(x)//441*441].reshape(-1,441); e=np.sqrt((b**2).mean(1)); a=e[e>e.max()*.1]; g=10**(db/20)/np.sqrt((a**2).mean()); x=x*g; return np.tanh(x*1.1)/1.1
def enc(x,r,br='48k',rate=24000):
    sf.write('/tmp/v.wav',x,r); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/v.wav','-ar',str(rate),'-ac','1','-b:a',br,'/tmp/v.mp3'],check=True); return base64.b64encode(open('/tmp/v.mp3','rb').read()).decode()
tot=0
for k,(text,err,d) in L.items():
    x,r=sf.read(f'{D}{int(k):02d}.wav',dtype='f4'); x=S.resample_poly(x,100,104); w=whisper(x,r)[:len(x)]; w=np.pad(w,(0,len(x)-len(w))); y=x+.85*w; b,a=S.butter(2,110/(r/2),'high'); y=S.lfilter(b,a,y); b,a=S.butter(1,5200/(r/2),'high'); y=y+.35*S.lfilter(b,a,y); y=fit(y,r); y=np.concatenate([np.zeros(int(.02*r)),y,np.zeros(int(.05*r))]); OUT[text]=enc(y,r); tot+=len(y)/r
# mine: only the middles of syllables, cut out of ordinary speech
sys.path.insert(0,'/home/claude/tts/st'); from syn import load,say; t=load(); B=[]
for s in('여기 어디지? 분명히 주차장에서 붙잡혔는데.','누가 저기 가만히 서 있네, 우산도 없이.','나 여기 와 본 적 있나, 아무도 없는 거 같은데.','어머니가 마루에 누워 노래하는 나무를 바라보네.'):
    x,r=say(t,s,5,1.,14); h=int(.005*r); e=np.sqrt(np.convolve(x**2,np.ones(int(.02*r))/int(.02*r),'same'))[::h]; P,_=S.find_peaks(e,height=e.max()*.35,distance=int(.09/.005))
    for p in P:
        n=int(.072*r); i=p*h-int(.022*r); q=x[max(0,i):i+n]
        if len(q)<n: continue
        a=q-q.mean(); c=np.correlate(a,a,'full')[n-1:]; lo,hi=int(r/260),int(r/90); m=lo+c[lo:hi].argmax(); f0=r/m; v=c[m]/c[0]
        if v>.55 and 105<f0<215: B.append((f0,v,q))
f=np.median([b[0] for b in B]); B=[b for b in B if abs(b[0]/f-1)<.22]; B.sort(key=lambda b:-b[1]); B=B[:16]; print('mumbles',len(B),'pitch',round(f))
gap=int(.10*r); y=np.zeros(0,'f4')
for f0,v,q in B:
    n=len(q); q=S.resample(q,int(n*f0/f)); n=len(q); w=np.ones(n); a,b=int(.007*r),int(.030*r); w[:a]=np.sin(np.linspace(0,np.pi/2,a))**2; w[-b:]=np.cos(np.linspace(0,np.pi/2,b))**2; q=q*w; q*=.16/np.sqrt((q**2).mean()); o=np.zeros(gap,'f4'); o[:min(n,gap)]=q[:gap]; y=np.concatenate([y,o])
OUT['*']=enc(y,r,'64k'); OUT['*n']=len(B); OUT['*s']=.10; json.dump(OUT,open('/home/claude/b4/m/d/novel/voice.json','w'),ensure_ascii=False,separators=(',',':')); print(round(tot,1),'s',os.path.getsize('/home/claude/b4/m/d/novel/voice.json')); sf.write('/tmp/vox/mum.wav',y,r)
