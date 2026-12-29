# swap.py out.json [line=take …] : the picked takes into voice.json. loudness, cut-off and breath as in pack_wet.py. "line=-" leaves the old one as it is, byte for byte
from base import *
def dress(x):
    x=trim(x); x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(R),'-ac','1','-i','-','-af','highpass=f=70','-f','f32le','-'],input=x.astype('f4').tobytes(),capture_output=True,check=True).stdout,'f4').copy(); f=int(.012*R); x[:f]*=np.linspace(0,1,f); f=int(.08*R); x[-f:]*=np.linspace(1,0,f)**1.5
    e=np.sqrt((x[:len(x)//240*240].reshape(-1,240)**2).mean(1)); g=10**(-18.5/20)/np.sqrt((e[e>e.max()*.1]**2).mean()); x=x*g; x=np.tanh(x*1.05)/1.05 if np.abs(x).max()>.85 else x; lead=0
    for i in range(0,len(x)-960,240): # the first place where there is voice and not only breath
        w=x[i:i+960]-x[i:i+960].mean(); q=(w**2).sum()
        if np.sqrt(q/960)<.05*e.max()*g: continue
        if (np.correlate(w,w,'full')[959:]/q)[60:200].max()>.55: lead=max(0,i/R-.02); break
    return np.concatenate([np.zeros(int(.02*R)),x,np.zeros(int(.05*R))]).astype('f4'),(round(float(lead)+.02,2) if lead>.15 else 0)
def enc(x):
    save(WORK+'/v.wav',x); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',WORK+'/v.wav','-ar',str(R),'-ac','1','-b:a','56k',WORK+'/v.mp3'],check=True); return base64.b64encode(open(WORK+'/v.mp3','rb').read()).decode()
def picks(a):
    B={int(k):n for k,n in json.load(open(WORK+'/pick.json')).items()}; B.update((int(q.split('=')[0]),q.split('=')[1]) for q in a); return {k:n for k,n in B.items() if n!='-'}
if __name__=='__main__':
    O=dict(V); L=dict(LEAD); B=picks(sys.argv[2:])
    for k,n in sorted(B.items()):
        y,l=dress(load(f'{WORK}/cut/{n}.wav')); O[K[k]]=enc(y); L.pop(K[k],0)
        if l: L[K[k]]=l
        print(k,K[k],n,round(len(y)/R,2),'lead' if l else '',l or '')
    O['~']=L; json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False,separators=(',',':')); print(len(B),'new,',len(O)-1-len(B),'as they were,',os.path.getsize(sys.argv[1])//1024,'KB')
