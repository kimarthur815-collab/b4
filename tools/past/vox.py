# vox.py who… : what the tall man, the crawler, the boxer and he who drives say, with VoxCPM2 (pip install voxcpm torch==2.11.0 torchaudio==2.11.0, the model from modelscope.cn OpenBMB/VoxCPM2 in $VOX). a voice is asked for in words, the first lines are said in it, and every piece after that goes on from the one before -> say/long0_v.wav ... boxer5_v.wav
import os,sys,torch,numpy as np,soundfile as sf; sys.path.insert(0,'/home/claude/cut'); from story import S; from voxcpm import VoxCPM
W={'long':('A Korean man in his late twenties, low dark hollow male voice, gloomy, exhausted and subdued, speaking slowly and very quietly to himself, no smile, heavy grief held back, serious film acting',
  (((0,1),1,(0,6.95,7.45,99)),((2,3),1,(.7,7.7,7.9,99)),((4,5,6),3,(.4,4.6,4.75,8.55,8.7,99)))), # which lines, the seed that was picked, and where each of them begins and ends in the piece
'crawler':('A Korean man about sixty, weak dry cracked male voice, throat full of dust, breathless, almost whispering, exhausted and dying, close to the microphone, no smile, serious film acting',
  (((0,1,2),1,(0,5.12,5.2,9.86,10.64,99)),((3,4,5),1,(0,5.06,6.12,9.84,10.38,99)))),
'boxer':('A Korean man about forty, a retired boxer, very low rough husky gravelly male voice, tired and worn out, speaking slowly and quietly to himself, plain and honest, sorrow held back, no smile, close to the microphone, serious film acting',
  (((0,1,2),3,(0,5.41,5.92,10.06,10.48,99)),((3,4,5),3,(.64,3.98,4.34,8.14,8.54,99)))),
'me':('A Korean man in his early thirties, low quiet male voice, confessing something on the telephone, shaken, short of breath, close to tears but holding them back, speaking slowly with pauses, plain and honest, no smile, close to the microphone, serious film acting',
  (((0,1,2),3,(0,2.92,2.92,8.6,8.6,99)),((3,4,5),3,(0,6.17,6.17,10.82,10.82,99)),((6,7,8),3,(0,2.67,2.67,5.42,5.42,99)),((9,10,11),3,(0,3.92,3.92,7.77,7.77,99))))}
if os.environ.get('THIN'): import thin,voxcpm.core as VC; VC.VoxCPM2Model.from_local=classmethod(lambda c,path,**k:thin.load(path)) # where there is less memory than the model needs twice
m=VoxCPM.from_pretrained(os.environ.get('VOX','/home/claude/tts/m/vox'),load_denoiser=False,optimize=False); R=m.tts_model.sample_rate
for w in sys.argv[1:]:
    HOW,PIECES=W[w]; L=[q[0] for q in S[w]]; before=None
    for k,(ii,seed,at) in enumerate(PIECES):
        s=' '.join(L[i] for i in ii); torch.manual_seed(seed); np.random.seed(seed); x=m.generate(text=s if before else f'({HOW}){s}',cfg_value=2.0,inference_timesteps=10,**(dict(prompt_wav_path=before[0],prompt_text=before[1],reference_wav_path=before[0]) if before else {})); before=(f'/tmp/vox{k}.wav',s); sf.write(before[0],x,R)
        for n,i in enumerate(ii): y=x[int(at[2*n]*R):int(at[2*n+1]*R)].copy(); f=int(.005*R); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); sf.write(f'/home/claude/cut/say/{w}{i}_v.wav',y,R); print(w,i,round(len(y)/R,2),'s',flush=True)
