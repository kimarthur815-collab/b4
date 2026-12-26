# deal.py : his lines and the radio's, the best take of each (best.json from pick.py) -> m/d/deal.json
# his run slower, like a tape, so that throat and pitch go down together, and then through dread.py. the radio's go through a small old loudspeaker, with the crowd of m/d/hall.json behind them
import json,base64,subprocess,sys,os,numpy as np,soundfile as sf,scipy.signal as sg
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); from dread import dread; D=os.path.join(HERE,'..','..','m','d'); T=sys.argv[1] if len(sys.argv)>1 else '/home/claude/tts'; rnd=np.random.default_rng(7)
def load(p,sr):
    x,s=sf.read(p); x=x if x.ndim==1 else x.mean(1); return sg.resample_poly(x,sr,s) if s!=sr else x
def trim(x,sr,a=.012,lead=.03,tail=.12):
    e=np.sqrt(np.convolve(x**2,np.ones(int(.02*sr))/int(.02*sr),'same')); on=np.nonzero(e>max(a*0+e.max()*.035,1e-4))[0]; i=max(0,on[0]-int(lead*sr)); j=min(len(x),on[-1]+int(tail*sr)); y=x[i:j].copy(); f=int(.012*sr); y[:f]*=np.linspace(0,1,f); g=int(.05*sr); y[-g:]*=np.linspace(1,0,g); return y
def loud(x,db): 
    e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same')); a=e[e>e.max()*.12]; return x*10**(db/20)/np.sqrt((a**2).mean())
def mp3(x,sr,kb,name):
    sf.write(f'/tmp/{name}.wav',np.clip(x,-.98,.98),sr); subprocess.run(['ffmpeg','-y','-v','error','-i',f'/tmp/{name}.wav','-ac','1','-codec:a','libmp3lame','-b:a',f'{kb}k','-ar',str(sr),f'/tmp/{name}.mp3'],check=True); return base64.b64encode(open(f'/tmp/{name}.mp3','rb').read()).decode()
def part(k,sr):
    H=json.load(open(os.path.join(D,'hall.json'))); open('/tmp/h.bin','wb').write(base64.b64decode(H[k])); subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/h.bin','-ac','1','-ar',str(sr),'/tmp/h.wav'],check=True); return sf.read('/tmp/h.wav')[0]
O={}; n=0
TAPE={'m14':(8,7)} # one word that nobody understands any more when it is that low
for k,p in json.load(open(f'{T}/p2/best.json')).items():
    sr=24000; x=trim(load(os.path.join(T,p),sr),sr,lead=.05); x=sg.resample_poly(x,*TAPE.get(k,(9,7))); x=dread(x,sr,1.0,low=-7.,whisper=-60. if k in TAPE else -18.,throat=.90,deep=.5); x=x+.58*sg.sosfilt(sg.butter(2,260,'lp',fs=sr,output='sos'),x); x=loud(trim(x,sr,lead=.10,tail=.45),-16); x=np.tanh(x*1.15)/1.05; O[k]=mp3(x,sr,56,k); n+=len(x)/sr; print(k,round(len(x)/sr,2),'s',len(O[k]))
sr=16000; crowd,roar=part('crowd',sr),part('roar_',sr); at=0; bp=sg.butter(4,[430,3100],'bp',fs=sr,output='sos'); pk=sg.iirpeak(1450,1.3,fs=sr)
for k,p in json.load(open(f'{T}/o9/best.json')).items():
    x=loud(trim(load(os.path.join(T,p),sr),sr,tail=.3),-16); a=int(.35*sr); m=len(x)+a+int(.45*sr); y=np.zeros(m); y[a:a+len(x)]=x
    c=np.resize(np.roll(crowd,-at),m); at+=m; c=c/np.sqrt((c**2).mean())*.030; h=np.resize(roar,m); h=h/np.sqrt((h**2).mean())*.030*(k in('r2','r3','r5','r7')); y=y+c+h
    y=sg.sosfilt(bp,y); y=y+.55*sg.lfilter(*pk,y); y=np.tanh(y*3.2)/2.1; w=np.zeros(m); w[rnd.integers(0,m,int(m/sr*14))]=rnd.uniform(-.5,.5,int(m/sr*14)); y+=sg.sosfilt(sg.butter(2,[900,5000],'bp',fs=sr,output='sos'),w)*.5+rnd.normal(0,.006,m)
    f=int(.14*sr); y[:f]*=np.linspace(0,1,f)**2; y[-f*2:]*=np.linspace(1,0,f*2)**2; O[k]=mp3(y*.8,sr,32,k); n+=m/sr; print(k,round(m/sr,2),'s',len(O[k]))
json.dump(O,open(os.path.join(D,'deal.json'),'w'),separators=(',',':')); print(round(n,1),'seconds',os.path.getsize(os.path.join(D,'deal.json')),'bytes')
