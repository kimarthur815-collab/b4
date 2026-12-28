# sheet.py out.mp3 number=file … : the number read out, then the voice; long silences shortened
import sys,numpy as np,soundfile as sf,scipy.signal as S,subprocess; sys.path.insert(0,'/home/claude/tts/st'); import syn
R=24000; N={8:'팔 번.',9:'구 번.',10:'십 번.',11:'십일 번.',12:'십이 번.',13:'십삼 번.',14:'십사 번.',15:'십오 번.',16:'십육 번.',17:'십칠 번.'}; syn.D='/home/claude/tts/st/sherpa-onnx-supertonic-3-tts-int8-2026-05-11/'; t=syn.load(); P=[np.zeros(int(R*.3),'f4')]; T=[]
def gaps(x,most=.75):
    h=int(.02*R); e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); q=e<.02*e.max()*1.2; o=[]; run=0
    for i,s in enumerate(q):
        run=run+1 if s else 0
        if run*h<=most*R: o.append(x[i*h:(i+1)*h])
    return np.concatenate(o)
for a in sys.argv[2:]:
    k,f=a.split('='); x,r=syn.say(t,N[int(k)],7,1.0,16); x=S.resample_poly(x,R,r).astype('f4'); m=np.where(np.abs(x)>.02)[0]; x=x[max(0,m[0]-400):m[-1]+1500]; x*=.09/np.sqrt((x[np.abs(x)>.02]**2).mean())
    y,r=sf.read(f,dtype='f4'); assert r==R; m=np.where(np.abs(y)>.012*np.abs(y).max()/.3)[0]; y=y[max(0,m[0]-1200):m[-1]+4800]; y=gaps(y); y=y*(.10/np.sqrt((y[np.abs(y)>.02]**2).mean())); y=np.tanh(y*1.1)/1.1; T.append((k,round(sum(map(len,P))/R,1))); P+=[x,np.zeros(int(R*.35),'f4'),y.astype('f4'),np.zeros(int(R*.7),'f4')]
v=np.concatenate(P); v*=min(1.6,.93/np.abs(v).max()); print(T,round(len(v)/R,1)); subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(R),'-ac','1','-i','-','-b:a','128k',sys.argv[1]],input=v.astype('f4').tobytes(),check=True)
