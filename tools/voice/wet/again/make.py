# make.py [first seed] [how many] : (NUM=1 the numbers for pair.py, LINES=0,6 only these) every line of lines.json said again, Qwen3-TTS Base, all from the same piece of her voice. what is done is kept, so it may be started again
import ctypes,gc,time,torch,warnings; warnings.filterwarnings('ignore')
from base import *
from qwen_tts import Qwen3TTSModel
a=int(sys.argv[1]) if len(sys.argv)>1 else 1; n=int(sys.argv[2]) if len(sys.argv)>2 else 2; me,of=map(int,os.environ.get('PART','0/1').split('/')); torch.set_num_threads(int(os.environ.get('T','4')))
def ref(k): # her recording just as it is: with the silence at its end cut off, or with livelier sentences of hers behind it, the breath goes out of her voice (h1-h2 falls from 12 dB to 9 and to 6)
    w,t=J['num'] if k=='num' else J['ref']; return (f'{ROOT}/tools/past/say/{w[5:]}.ogg' if k=='num' else f'{HERE}/../ref_s.flac'),t
D=[]; only=[int(x) for x in os.environ.get('LINES','').split(',') if x] or list(LINES); N='일 이 삼 사 오 육 칠 팔 구 십'.split()
for s in range(a,a+n):
    for k in only:
        for i,t in ways(k): D.append((f"{k:02d}_{'t' if p(t)==p(K[k]) or i>7 else 'c'}{i}_r_{s}",t,'r',s))
D+=[(f'num_{i+1}',N[i]+' 번.','num',1) for i in range(10)] if 'NUM' in os.environ else [] # somebody else reads the numbers out, for pair.py
D=[d for i,d in enumerate(D) if i%of==me and not os.path.exists(f'{WORK}/say/{d[0]}.wav')]; print(len(D),'to say',flush=True)
if D:
    who=lambda x:(lambda e:e/np.linalg.norm(e))(m.model.extract_speaker_embedding(audio=np.asarray(x,'f4'),sr=R).float().numpy().ravel()); m=Qwen3TTSModel.from_pretrained(os.environ.get('BASE','/home/claude/tts/base'),device_map='cpu',dtype=torch.bfloat16 if 'avx512_bf16' in open('/proc/cpuinfo').read() else torch.float32,attn_implementation='sdpa'); C={}; HER=None; free=ctypes.CDLL('libc.so.6').malloc_trim
    with torch.no_grad():
        for z in (m.model,getattr(m.model,'speech_tokenizer',None)):
            for w in (z.parameters() if hasattr(z,'parameters') else ()): w.data=w.data.clone() # into memory, see clone.py
    st=m.model.speech_tokenizer; one=st.decode; LONG=[0]
    def few(c): # the sound of the recording before it is not needed again: 25 steps of it are enough to go on from, as in chunked_decode
        k=max(0,LONG[0]-25); w,sr=one([{'audio_codes':c['audio_codes'][k:]}]); n=len(w[0])/(len(c['audio_codes'])-k); return np.concatenate([np.zeros(round(k*n),'f4'),w[0]]),sr
    st.decode=lambda L:(lambda W:([w for w,_ in W],W[0][1]))([few(c) for c in L]) # one after the other, or memory runs out
    # like: how much the machine takes it for the woman of ref_s.flac
    B=int(os.environ.get('BATCH','20')); D.sort(key=lambda d:(d[3],d[2],len(d[1]))) # those of one length together, many at once: four times as fast
    while D:
        G=[d for d in D[:B] if d[2:]==D[0][2:]]; D=D[len(G):]; r,s=G[0][2:]
        if r not in C: f,w=ref(r); C[r]=m.create_voice_clone_prompt(ref_audio=f,ref_text=w,x_vector_only_mode=False)
        LONG[0]=len(C[r][0].ref_code); torch.manual_seed(s*100+len(G[0][1])); np.random.seed(s); b=time.time(); X,sr=m.generate_voice_clone(text=[g[1] for g in G],language='Korean',voice_clone_prompt=C[r],temperature=.9 if s%2 else 1.1,max_new_tokens=int(35+3.4*max(len(p(g[1])) for g in G))); assert sr==R; HER=who(trim(load(HERE+'/../ref_s.flac'))) if HER is None else HER
        for (name,*_),x in zip(G,X): like=round(float(who(x)@HER),3); json.dump(like,open(f'{WORK}/say/{name}.like','w')); save(f'{WORK}/say/{name}.part.wav',x); os.rename(f'{WORK}/say/{name}.part.wav',f'{WORK}/say/{name}.wav'); print(name,like,round(len(x)/sr,2),flush=True)
        print(len(G),'in',round(time.time()-b,1),'s,',len(D),'left',flush=True); gc.collect(); free(0)
print('ALL')
