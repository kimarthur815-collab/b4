# pick.py dir texts.json : of several takes of one line the one that is understood best, and does not dawdle -> best.json
import sys,json,glob,re,torch,soundfile as sf,librosa,numpy as np,warnings,difflib; warnings.filterwarnings('ignore')
from transformers import WhisperForConditionalGeneration,WhisperProcessor
P=WhisperProcessor.from_pretrained('wh'); M=WhisperForConditionalGeneration.from_pretrained('wh',dtype=torch.bfloat16).eval(); d,T=sys.argv[1],{j['id']:j['text'] for j in json.load(open(sys.argv[2]))}; B={}
N=lambda s:re.sub(r'[^가-힣0-9]','',s).replace('니가','네가')
for k,t in T.items():
    L=[]
    for f in sorted(glob.glob(f'{d}/{k}_*.wav')):
        x,sr=sf.read(f); y=librosa.resample(x,orig_sr=sr,target_sr=16000); q=P(y,sampling_rate=16000,return_tensors='pt').input_features.to(torch.bfloat16)
        with torch.no_grad(): o=M.generate(q,language='ko',task='transcribe',max_new_tokens=70,return_dict_in_generate=True,output_scores=True,num_beams=1)
        s=M.compute_transition_scores(o.sequences,o.scores,normalize_logits=True)[0].float(); h=P.batch_decode(o.sequences,skip_special_tokens=True)[0].strip(); m=difflib.SequenceMatcher(None,N(t),N(h)).ratio(); r=librosa.feature.rms(y=y,frame_length=512,hop_length=160)[0]; on=np.nonzero(r>r.max()*.05)[0]; dur=(on[-1]-on[0])/100; sure=float(s.exp().mean()); L.append((round(m*.7+sure*.3-max(0,dur/max(2,len(N(t)))-.32)*.5,3),f,h,round(dur,2),round(sure,2)))
    L.sort(reverse=True); B[k]=L[0][1]; print(k,t,'|',*[f'{a[1].split("_")[-1]} {a[0]} "{a[2]}" {a[3]}s' for a in L],flush=True)
json.dump(B,open(f'{d}/best.json','w'))
