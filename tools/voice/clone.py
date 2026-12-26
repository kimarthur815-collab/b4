# clone.py ref.wav "ref text" jobs.json outdir : the same man says it again, in another way (Qwen3-TTS Base)
import ctypes,gc,json,sys,time,torch,numpy as np,soundfile as sf,warnings,os; warnings.filterwarnings('ignore')
from qwen_tts import Qwen3TTSModel
ref,rt,jobs,out=sys.argv[1],sys.argv[2],json.load(open(sys.argv[3])),sys.argv[4]; os.makedirs(out,exist_ok=True); torch.set_num_threads(2); t=time.time()
m=Qwen3TTSModel.from_pretrained('/home/claude/tts/base',device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
with torch.no_grad():
    for q in (m.model,getattr(m.model,'speech_tokenizer',None)):
        for p in (q.parameters() if hasattr(q,'parameters') else ()): p.data=p.data.clone() # into memory: read from the disk again and again it takes five times as long
print('loaded',round(time.time()-t,1),flush=True)
C={}; trim=ctypes.CDLL('libc.so.6').malloc_trim; gc.collect(); trim(0)
for x in (False,True): C[x]=m.create_voice_clone_prompt(ref_audio=ref,ref_text=rt,x_vector_only_mode=x)
for j in jobs:
    for s in range(j.get('seed',1),j.get('seed',1)+j.get('n',1)):
        p=f"{out}/{j['id']}_{s}.wav"
        if os.path.exists(p): continue
        torch.manual_seed(s); np.random.seed(s); t=time.time(); kw={k:j[k] for k in('temperature','top_p','top_k','repetition_penalty') if k in j}
        w,sr=m.generate_voice_clone(text=j['text'],language='Korean',voice_clone_prompt=C[bool(j.get('x'))],max_new_tokens=j.get('max',160),**kw); sf.write(p,w[0],sr); print(p,sr,round(len(w[0])/sr,2),'s in',round(time.time()-t,1),flush=True); del w; gc.collect(); trim(0)
