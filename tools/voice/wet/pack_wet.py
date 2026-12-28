# her voice for the visual novel: the picked takes -> m/d/novel/voice.json. '~': how long she draws breath before the first word of a line
import json,base64,subprocess,sys,os,re,numpy as np,soundfile as sf,scipy.signal as S
from pick import B,L,trim,p
MINE={5:'05_4',34:'34_4',17:'17_1'}; OUT={}; LEAD={}; tot=0; R=24000; b_,a_=S.butter(2,70/(R/2),'high'); os.makedirs('fin',exist_ok=True)
def enc(x):
    sf.write('/tmp/v.wav',x,R,subtype='PCM_16'); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/v.wav','-ar',str(R),'-ac','1','-b:a','56k','/tmp/v.mp3'],check=True); return base64.b64encode(open('/tmp/v.mp3','rb').read()).decode()
for k,s in enumerate(L):
    if not p(s): continue
    n=MINE.get(k,B[k][1]); x,r=sf.read(f'say/{n}.wav',dtype='f4'); assert r==R; x,_=trim(x if x.ndim==1 else x.mean(1),r); x=S.lfilter(b_,a_,x).astype('f4'); f=int(.012*R); x[:f]*=np.linspace(0,1,f); f=int(.08*R); x[-f:]*=np.linspace(1,0,f)**1.5
    h=x[:len(x)//240*240].reshape(-1,240); e=np.sqrt((h**2).mean(1)); a=e[e>e.max()*.1]; x=x*10**(-18.5/20)/np.sqrt((a**2).mean()); m=np.abs(x).max(); x=np.tanh(x*1.05)/1.05 if m>.85 else x
    # the first place where there is voice and not only breath
    lead=0
    for i in range(0,len(x)-960,240):
        w=x[i:i+960]-x[i:i+960].mean(); q=(w**2).sum()
        if np.sqrt(q/960)<.05*e.max()*(10**(-18.5/20)/np.sqrt((a**2).mean())): continue
        c=np.correlate(w,w,'full')[959:]/q
        if c[60:200].max()>.55: lead=max(0,i/R-.02); break
    if lead>.15: LEAD[s]=round(float(lead)+.02,2)
    y=np.concatenate([np.zeros(int(.02*R)),x,np.zeros(int(.05*R))]).astype('f4'); sf.write(f'fin/{k:02d}.wav',y,R); OUT[s]=enc(y); tot+=len(y)/R; print(k,n,round(len(y)/R,2),round(float(np.abs(y).max()),2),'lead' if s in LEAD else '',flush=True)
OUT['~']=LEAD; q=sys.argv[1]; json.dump(OUT,open(q,'w'),ensure_ascii=False,separators=(',',':')); print(len(OUT)-1,'lines',round(tot,1),'s',os.path.getsize(q)//1024,'KB',LEAD)
