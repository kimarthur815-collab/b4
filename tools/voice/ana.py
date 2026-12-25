# ana.py out.jpg files... : what is really said, when each syllable begins, and the tune
import sys,json,numpy as np,torch,soundfile as sf,librosa,parselmouth,cv2,warnings; warnings.filterwarnings('ignore')
from transformers import Wav2Vec2ForCTC,Wav2Vec2Processor
P=Wav2Vec2Processor.from_pretrained('w2v'); M=Wav2Vec2ForCTC.from_pretrained('w2v').eval(); V=P.tokenizer.get_vocab(); I={v:k for k,v in V.items()}; blank=P.tokenizer.pad_token_id
def align(lp,ids):
    # forced alignment (viterbi) over blank/label states
    T=lp.shape[0]; S=[blank]; 
    for i in ids: S+= [i,blank]
    D=np.full((T,len(S)),-1e9); B=np.zeros((T,len(S)),int); D[0,0]=lp[0,S[0]]; D[0,1]=lp[0,S[1]]
    for t in range(1,T):
        for s in range(len(S)):
            c=[(D[t-1,s],s)]; 
            if s>0: c.append((D[t-1,s-1],s-1))
            if s>1 and S[s]!=blank and S[s]!=S[s-2]: c.append((D[t-1,s-2],s-2))
            v,b=max(c); D[t,s]=v+lp[t,S[s]]; B[t,s]=b
    s=len(S)-1 if D[-1,-1]>D[-1,-2] else len(S)-2; path=[s]
    for t in range(T-1,0,-1): s=B[t,s]; path.append(s)
    path=path[::-1]; return [ (min(t for t,p in enumerate(path) if p==2*k+1),max(t for t,p in enumerate(path) if p==2*k+1)) for k in range(len(ids))],D[-1].max()/T
def f0(x,sr,lo=60,hi=500):
    p=parselmouth.Sound(x.astype(float),sr).to_pitch_ac(time_step=.01,pitch_floor=lo,pitch_ceiling=hi); return p.xs(),p.selected_array['frequency']
if __name__=='__main__':
    R=[]
    for f in sys.argv[2:]:
        x,sr=sf.read(f); x=x if x.ndim==1 else x.mean(1); y=librosa.resample(x,orig_sr=sr,target_sr=16000); 
        with torch.no_grad(): lp=torch.log_softmax(M(P(y,sampling_rate=16000,return_tensors='pt').input_values).logits[0],-1).numpy()
        ids=lp.argmax(1); said=''.join(I[i] for k,i in enumerate(ids) if i!=blank and (k==0 or i!=ids[k-1])).replace('|',' ')
        line='무궁화꽃이피었습니다'; al,sc=align(lp,[V[c] for c in line]); hop=len(y)/16000/lp.shape[0]; t=[round(a*hop,2) for a,b in al]
        X,F=f0(x,sr); v=F>0; st=[]; 
        for k in range(10):
            a=t[k]; b=t[k+1] if k<9 else min(a+.6,len(x)/sr); q=F[(X>=a)&(X<b)&v]; st.append(round(float(12*np.log2(np.median(q)/110)),1) if len(q)>2 else None)
        print(f,round(len(x)/sr,2),'s |',said,'| score',round(sc,2),'\n   at',t,'\n   tune (semitones over 110)',st,'rms',round(float(np.sqrt((x**2).mean())),3),'peak',round(float(abs(x).max()),2))
        S=librosa.amplitude_to_db(np.abs(librosa.stft(x,n_fft=1024,hop_length=240)),ref=np.max)[:340]; W=1500; g=cv2.resize(((S[::-1]+75)/75*255).clip(0,255).astype(np.uint8),(W,230)); g=cv2.applyColorMap(g,cv2.COLORMAP_INFERNO); D=len(x)/sr
        for a,b in zip(X,F):
            if b>0: cv2.circle(g,(int(a/D*W),int(229-(b-50)/450*229)),2,(255,255,80),-1)
        for k,a in enumerate(t): cv2.line(g,(int(a/D*W),0),(int(a/D*W),229),(120,255,120),1); cv2.putText(g,str(k),(int(a/D*W)+3,12),0,.42,(255,255,255),1)
        cv2.putText(g,f.split('/')[-1]+f' {D:.1f}s',(6,224),0,.5,(255,255,255),1); R.append(g)
    cv2.imwrite(sys.argv[1],np.vstack(R),[1,90])
