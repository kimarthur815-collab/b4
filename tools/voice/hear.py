# hear.py files... : what a second listener understands
import sys,torch,soundfile as sf,librosa,warnings; warnings.filterwarnings('ignore')
from transformers import WhisperForConditionalGeneration,WhisperProcessor
P=WhisperProcessor.from_pretrained('wh'); M=WhisperForConditionalGeneration.from_pretrained('wh',dtype=torch.bfloat16).eval()
for f in sys.argv[1:]:
    x,sr=sf.read(f); x=x if x.ndim==1 else x.mean(1); y=librosa.resample(x,orig_sr=sr,target_sr=16000); q=P(y,sampling_rate=16000,return_tensors='pt').input_features.to(torch.bfloat16)
    with torch.no_grad(): o=M.generate(q,language='ko',task='transcribe',max_new_tokens=60,return_dict_in_generate=True,output_scores=True,num_beams=1)
    s=M.compute_transition_scores(o.sequences,o.scores,normalize_logits=True)[0].float(); print(f,'|',P.batch_decode(o.sequences,skip_special_tokens=True)[0].strip(),'| sure',round(float(s.exp().mean()),2))
