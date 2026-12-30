# gen2.py jobs.json outdir : [[name,text,seed],…] said by Qwen3-TTS Base from ref_s.flac just as it is (no. 12). what is done is kept
import ctypes,gc,time,json,os,sys,torch,numpy as np,warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,'/home/claude/b4/tools/voice/wet/again')
from base import *
from qwen_tts import Qwen3TTSModel
O=sys.argv[2]+'/'; os.makedirs(O,exist_ok=True); torch.set_num_threads(4); D=[d for d in json.load(open(sys.argv[1])) if not os.path.exists(O+d[0]+'.wav')]; print(len(D),'to say',flush=True)
dt=torch.bfloat16 if 'avx512_bf16' in open('/proc/cpuinfo').read() else torch.float32; m=Qwen3TTSModel.from_pretrained('/home/claude/tts/base',device_map='cpu',dtype=dt,attn_implementation='sdpa'); LONG=[0]
with torch.no_grad():
    for z in (m.model,getattr(m.model,'speech_tokenizer',None)):
        for w in (z.parameters() if hasattr(z,'parameters') else ()): w.data=w.data.clone()
st=m.model.speech_tokenizer; one=st.decode
def few(c):
    k=max(0,LONG[0]-25); w,sr=one([{'audio_codes':c['audio_codes'][k:]}]); q=len(w[0])/(len(c['audio_codes'])-k); return np.concatenate([np.zeros(round(k*q),'f4'),w[0]]),sr
st.decode=lambda L:(lambda W:([w for w,_ in W],W[0][1]))([few(c) for c in L])
C=m.create_voice_clone_prompt(ref_audio=HERE+'/../ref_s.flac',ref_text=J['ref'][1],x_vector_only_mode=False); LONG[0]=len(C[0].ref_code)
D.sort(key=lambda d:(d[2],len(d[1])))
while D:
    G=[d for d in D if d[2]==D[0][2]][:12]; D=[d for d in D if d not in G]; b=time.time(); torch.manual_seed(G[0][2]*77+len(G[0][1])); np.random.seed(G[0][2])
    X,sr=m.generate_voice_clone(text=[g[1] for g in G],language='Korean',voice_clone_prompt=C,temperature=.9 if G[0][2]%2 else .75,max_new_tokens=int(50+3.6*max(len(p(g[1])) for g in G)))
    for (k,t,s),x in zip(G,X): save(O+k+'.part.wav',x); os.rename(O+k+'.part.wav',O+k+'.wav')
    print([g[0] for g in G],round(time.time()-b),'s',len(D),'left',flush=True); gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0)
print('ALL')
