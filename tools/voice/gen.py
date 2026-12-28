# gen.py jobs.json outdir : lines spoken by Qwen3-TTS VoiceDesign. a job: {"id","text","how","seed",...}
import ctypes,gc,json,sys,time,torch,numpy as np,soundfile as sf,warnings; warnings.filterwarnings('ignore')
from qwen_tts import Qwen3TTSModel
jobs=json.load(open(sys.argv[1])); out=sys.argv[2]; import os; os.makedirs(out,exist_ok=True); torch.set_num_threads(2); t=time.time()
m=Qwen3TTSModel.from_pretrained('/home/claude/tts/vd',device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
with torch.no_grad():
    for q in (m.model,getattr(m.model,'speech_tokenizer',None)):
        for p in (q.parameters() if hasattr(q,'parameters') else ()): p.data=p.data.clone() # into memory: read from the disk again and again it takes five times as long
print('loaded',round(time.time()-t,1),flush=True); trim=ctypes.CDLL('libc.so.6').malloc_trim; gc.collect(); trim(0)
for j in jobs:
    for s in range(j.get('seed',1),j.get('seed',1)+j.get('n',1)):
        p=f"{out}/{j['id']}_{s}.wav"
        if os.path.exists(p): continue
        torch.manual_seed(s); np.random.seed(s); t=time.time(); kw={k:j[k] for k in('temperature','top_p','top_k','repetition_penalty','max_new_tokens') if k in j}; kw.setdefault('max_new_tokens',220)
        w,sr=m.generate_voice_design(text=j['text'],language='Korean',instruct=j['how'],**kw); sf.write(p,w[0],sr); print(p,sr,round(len(w[0])/sr,2),'s in',round(time.time()-t,1),flush=True); del w; gc.collect(); trim(0)
