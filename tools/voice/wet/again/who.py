# who.py : who speaks. every phrase of a line held against ref_s.flac by three speaker models (modelscope iic: speech_campplus_sv_zh-cn_16k-common, speech_campplus_sv_zh_en_16k-common_advanced, speech_eres2netv2_sv_zh-cn_16k-common in /home/claude/spk/m). z(x): 0 as in her own recording, below -4 somebody else
import sys,os,types,numpy as np,torch,soundfile as sf,scipy.signal as ss,importlib.util
P='/home/claude/tts/v/lib/python3.12/site-packages/modelscope/models/audio/sv/'
torch.set_num_threads(4)
from modelscope.models.audio.sv.DTDNN import CAMPPlus
from modelscope.models.audio.sv.ERes2NetV2 import ERes2NetV2
import torchaudio.compliance.kaldi as K
M='/home/claude/spk/m/'
def L(m,f):
    d=torch.load(M+f,map_location='cpu',weights_only=True); print(f,m.load_state_dict(d,strict=False)); return m.eval()
MOD={'cam':L(CAMPPlus(80,192),'cam.bin'),'cam2':L(CAMPPlus(80,192),'cam2.pt'),'er2':L(ERes2NetV2(embed_dim=192,baseWidth=26,scale=2,expansion=2),'er2.ckpt')}
def load(f,sr=16000):
    x,r=sf.read(f,dtype='f4'); x=x if x.ndim==1 else x.mean(1); g=np.gcd(r,sr); return ss.resample_poly(x,sr//g,r//g).astype('f4')
@torch.no_grad()
def emb(x):
    x=np.asarray(x,'f4'); x=x/(np.sqrt((x**2).mean())+1e-9)*.05
    f=K.fbank(torch.tensor(x)[None],num_mel_bins=80,sample_frequency=16000,dither=0.); f=(f-f.mean(0,keepdim=True))[None]; o={}
    for k,m in MOD.items():
        e=m(f); e=(e[-1] if isinstance(e,(tuple,list)) else e)[0].numpy(); o[k]=e/np.linalg.norm(e)
    return o
cos=lambda a,b:np.array([float(a[k]@b[k]) for k in MOD])
def pieces(x,r=16000,gap=.15,th=.045): # phrases between pauses
    h=int(.01*r); e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); on=e>th*np.percentile(e,95); P=[]; s=None
    for i,v in enumerate(list(on)+[False]):
        if v and s is None: s=i
        if not v and s is not None:
            if P and (s-P[-1][1])*h/r<gap: P[-1][1]=i
            else: P.append([s,i])
            s=None
    return [(a*h,b*h) for a,b in P if (b-a)*h/r>.12]
import json; HERE=os.path.dirname(os.path.abspath(__file__))
_ref=load(HERE+'/../ref_s.flac'); RR=emb(np.concatenate([_ref[a:b] for a,b in pieces(_ref) if b-a>.32*16000])); _T={float(k):v for k,v in json.load(open(HERE+'/who_usual.json')).items()}; _L=sorted(_T)
def z(x):
    o=[]
    for a,b in pieces(x):
        s=(b-a)/16000
        if s<.32: continue
        c=cos(emb(x[a:b]),RR).mean(); o.append((round(a/16000,2),round(b/16000,2),round(float((c-np.interp(s,_L,[_T[l][0] for l in _L]))/np.interp(s,_L,[_T[l][1] for l in _L])),1)))
    return o
def tail(x): # the last word alone
    P=pieces(x); a,b=P[-1]; n=int(.55*16000); return z(x[max(a,b-n):b])[0][2] if b-a>.4*16000 else None
