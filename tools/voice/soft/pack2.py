# her voice for the visual novel -> m/d/novel/voice.json. '~': how long she draws breath before the first word of a line
import json,base64,subprocess,numpy as np,soundfile as sf,os,sys
D=sys.argv[1]+'/'; L=json.load(open(D+'list.json')); OUT={}; B={}; tot=0
def enc(x,r,br='48k',rate=24000):
    sf.write('/tmp/v.wav',x,r); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/v.wav','-ar',str(rate),'-ac','1','-b:a',br,'/tmp/v.mp3'],check=True); return base64.b64encode(open('/tmp/v.mp3','rb').read()).decode()
for k in sorted(L,key=int):
    text,err,d=L[k]; x,r=sf.read(f'{D}{int(k):02d}.wav',dtype='f4'); b=x[:len(x)//441*441].reshape(-1,441); e=np.sqrt((b**2).mean(1)); a=e[e>e.max()*.1]; x=x*10**(-19./20)/np.sqrt((a**2).mean()); x=np.tanh(x*1.05)/1.05
    # the first place where there is voice and not only breath
    e=np.convolve(e,np.ones(5)/5,'same'); on=np.argmax(e>e.max()*.30)*441/r; lead=max(0,on-.06); 
    if lead>.12: B[text]=round(lead+.02,2)
    y=np.concatenate([np.zeros(int(.02*r)),x,np.zeros(int(.05*r))]).astype('f4'); OUT[text]=enc(y,r); tot+=len(y)/r
OUT['~']=B; p='/home/claude/b4/m/d/novel/voice.json'; json.dump(OUT,open(p,'w'),ensure_ascii=False,separators=(',',':')); print(len(L),'lines',round(tot,1),'s',os.path.getsize(p)//1024,'KB; breath before',len(B),B)
