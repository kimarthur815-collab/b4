# pack.py : the two takes of his line -> m/d/chant.json. where every syllable begins and ends, and which part of it is the vowel, was read off the spectrogram (zoom.py)
import numpy as np,soundfile as sf,subprocess,json,base64,sys
from scipy.signal import butter,sosfiltfilt
SR=24000; D=sys.argv[1] if len(sys.argv)>1 else '/home/claude/tts'
# begin, end of what is heard, vowel from, vowel to
SLOW=dict(f='o5/g_102.wav',s=[.015,.302,.505,1.508,1.718,2.888,3.085,3.250,3.525,3.698],e=[.302,.505,.950,1.718,2.250,3.085,3.250,3.525,3.698,4.090],v=[[.125,.240],[.345,.490],[.560,.800],[1.545,1.655],[1.950,2.110],[3.048,3.080],[3.100,3.230],[3.465,3.515],[3.600,3.655],[3.720,3.900]])
FAST=dict(f='o6/q_42.wav',s=[.545,.828,1.020,1.248,1.412,1.628,1.755,1.865,2.065,2.212],e=[.828,1.020,1.248,1.412,1.628,1.755,1.865,2.065,2.212,2.580],v=[[.635,.740],[.865,1.000],[1.045,1.130],[1.275,1.345],[1.505,1.530],[1.728,1.752],[1.765,1.850],[2.025,2.060],[2.120,2.185],[2.225,2.400]])
HISS=(4,5,7) # chi, pi, seu: they begin with nothing but air
def even(x,T,a): # the end of the line is much weaker than its beginning: every vowel comes nearer to the loudest one. the air before it does not get louder with it
    t=lambda v:int((v-a)*SR); q=np.array([np.sqrt((x[t(u):t(v)]**2).mean()) for u,v in T['v']]); g=np.clip((q.max()/q)**.62,1,3.2); P=[]
    for n,(s,e,(u,v)) in enumerate(zip(T['s'],T['e'],T['v'])): o=min(.72,g[n]) if n in HISS else g[n]; P+=[(s+.006,o),(max(s+.007,u-.012),o),(u+.012,g[n]),(max(u+.013,v),g[n])]
    k=np.interp(np.arange(len(x))/SR+a,[p for p,_ in P],[v for _,v in P]); w=np.hanning(int(.012*SR)); return x*np.convolve(np.pad(k,(len(w),len(w)),'edge'),w/w.sum(),'same')[len(w):-len(w)]
out=[np.zeros(int(.05*SR))]; t=np.arange(int(.004*SR))/SR; out+=[.8*np.sin(2*np.pi*3000*t)*np.sin(np.pi*t/.004),np.zeros(int(.12*SR))]; J={'mark':.052}
for k,T in (('slow',SLOW),('fast',FAST)):
    x,sr=sf.read(f"{D}/{T['f']}"); assert sr==SR; x=sosfiltfilt(butter(2,75,'high',fs=SR,output='sos'),x); a=max(0,T['s'][0]-.03); y=x[int(a*SR):int((T['e'][-1]+.12)*SR)]; y=even(y,T,a); y=y-.35*sosfiltfilt(butter(2,5200,'high',fs=SR,output='sos'),y); y*=.19/np.sqrt((y[np.abs(y)>.02*np.abs(y).max()]**2).mean()); y=np.tanh(y*1.05)/1.05
    n=int(.02*SR); y[:n]*=np.linspace(0,1,n); y[-n:]*=np.linspace(1,0,n); at=sum(map(len,out))/SR-a; f=lambda v: round(v+at,3); J[k]=dict(s=[f(v) for v in T['s']],e=[f(v) for v in T['e']],v=[[f(p),f(q)] for p,q in T['v']]); out+=[y,np.zeros(int(.1*SR))]; print(k,round(len(y)/SR,2),'s peak',round(float(np.abs(y).max()),2))
x=np.concatenate(out).astype(np.float32); sf.write('/tmp/chant.wav',x,SR); p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','64k','-f','mp3','-'],input=x.tobytes(),capture_output=True); assert p.returncode==0,p.stderr; J['a']=base64.b64encode(p.stdout).decode(); json.dump(J,open('m/d/chant.json','w'),separators=(',',':')); print(len(x)/SR,'s',len(p.stdout),'bytes')
