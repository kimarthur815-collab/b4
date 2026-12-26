# feel.py files... : how a voice is, in numbers. low and rough and slow is frightening, high and clear and even is not
import sys,numpy as np,soundfile as sf,parselmouth,librosa,warnings; warnings.filterwarnings('ignore')
from parselmouth.praat import call
for f in sys.argv[1:]:
    x,sr=sf.read(f); x=x if x.ndim==1 else x.mean(1); s=parselmouth.Sound(x.astype(float),sr); p=s.to_pitch_ac(time_step=.01,pitch_floor=45,pitch_ceiling=500); F=p.selected_array['frequency']; v=F>0
    h=s.to_harmonicity_cc(time_step=.01,minimum_pitch=50); H=h.values[0]; H=H[H>-150]; r=librosa.feature.rms(y=x,frame_length=1024,hop_length=240)[0]; on=r>r.max()*.06; S=np.abs(librosa.stft(x,n_fft=1024,hop_length=240))**2; fr=librosa.fft_frequencies(sr=sr,n_fft=1024); m=on[:S.shape[1]]; S=S[:,m]; c=(S.sum(1)*fr).sum()/S.sum(); lo=10*np.log10(S[(fr>60)&(fr<250)].sum()/S[(fr>250)&(fr<1200)].sum()); hi=10*np.log10(S[(fr>2500)&(fr<8000)].sum()/S[(fr>250)&(fr<1200)].sum())
    try: pp=call(s,'To PointProcess (periodic, cc)',45,500); jit=call(pp,'Get jitter (local)',0,0,.0001,.03,1.6)*100; shi=call([s,pp],'Get shimmer (local)',0,0,.0001,.03,1.6,1.8)*100
    except Exception: jit=shi=float('nan')
    print(f"{f:28s} {len(x)/sr:5.2f}s speaks {on.mean()*100:3.0f}%  tone in {v[on[:len(v)]].mean()*100 if len(v)>=len(on) else v.mean()*100:3.0f}%  pitch {np.median(F[v]) if v.any() else 0:4.0f} ({np.percentile(F[v],10) if v.any() else 0:3.0f}-{np.percentile(F[v],90) if v.any() else 0:3.0f})  harmonic {np.median(H):5.1f} dB  jitter {jit:4.1f} shimmer {shi:4.1f}  centre {c:5.0f}  low {lo:5.1f} high {hi:5.1f}")
