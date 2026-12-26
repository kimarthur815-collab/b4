# dread.py in.wav out.wav [slow] [low dB] [whisper dB] [room dB] : the same words, but not from a throat one wants to stand next to.
# under the voice lies its own double, an octave deeper and with a longer throat, and over it a whisper that says the same a moment before he does
import sys,numpy as np,soundfile as sf,parselmouth,pyworld as pw,scipy.signal as sg
from parselmouth.praat import call
def one(x): return x if x.ndim==1 else x.mean(1)
def loud(x,db=-18):
    e=np.sqrt(np.convolve(x**2,np.ones(1200)/1200,'same')); a=e[e>e.max()*.1]; return x*10**(db/20)/np.sqrt((a**2).mean()+1e-12)
def fit(y,n): return y[:n] if len(y)>=n else np.pad(y,(0,n-len(y)))
def dread(x,sr,slow=1.10,low=-10.,whisper=-17.,room=-21.,throat=.84,deep=.52,drive=1.2,ahead=.05,squeeze=.20,seed=4):
    rnd=np.random.default_rng(seed); x=np.concatenate([np.zeros(int(.12*sr)),x]); s=parselmouth.Sound(x.astype(np.float64),sr)
    if slow!=1: s=call(s,'Lengthen (overlap-add)',45,400,slow)
    x=loud(s.values[0]); n=len(x); f0,t=pw.harvest(x,sr,f0_floor=45,f0_ceil=420,frame_period=5.); f0=pw.stonemask(x,f0,t,sr); N=pw.get_cheaptrick_fft_size(sr,47.); sp=pw.cheaptrick(x,f0,t,sr,f0_floor=47.,fft_size=N); ap=pw.d4c(x,f0,t,sr,fft_size=N)
    # a longer throat: everything it is made of moves down
    k=sp.shape[1]; ax=np.arange(k); warp=lambda S,r:np.stack([np.interp(ax/r,ax,q) for q in S]); sl=np.maximum(warp(sp,throat),1e-12); al=np.clip(warp(ap,throat),1e-4,1)
    j=1+.022*sg.lfilter([.12],[1,-.88],rnd.standard_normal(len(f0)))*3; y=fit(pw.synthesize(f0*deep*j,sl,np.clip(al*1.0+.12,0,1),sr,5.),n)
    w=fit(pw.synthesize(np.zeros_like(f0),np.maximum(warp(sp,.93),1e-12),np.ones_like(ap),sr,5.),n); w=sg.sosfilt(sg.butter(2,500,'hp',fs=sr,output='sos'),w); d=int(ahead*sr); w=np.concatenate([w[d:],np.zeros(d)])
    z=x+loud(y)*10**(low/20)+loud(w)*10**(whisper/20)
    # close to the ear: more weight below, a throat that is torn
    z=z+.55*sg.sosfilt(sg.butter(2,190,'lp',fs=sr,output='sos'),z); z=sg.sosfilt(sg.butter(2,48,'hp',fs=sr,output='sos'),z); e=np.sqrt(sg.sosfiltfilt(sg.butter(1,14,'lp',fs=sr,output='sos'),z**2).clip(1e-9)); g=(e/(e.max()*.5)).clip(.02,None)**(-squeeze); z=loud(z*np.minimum(g,2.6),-15); z=np.tanh(z*drive)/np.tanh(drive)
    # bare concrete round it, dark
    m=int(1.5*sr); ir=rnd.standard_normal(m)*np.exp(-np.arange(m)/sr*4.4); ir=sg.sosfilt(sg.butter(2,[180,2100],'bp',fs=sr,output='sos'),ir); ir[:int(.018*sr)]=0
    for q,a in((.021,.9),(.034,.6),(.049,.5),(.073,.35)): ir[int(q*sr)]+=a*abs(ir).max()*6
    z=np.concatenate([z,np.zeros(int(.7*sr))]); r=sg.fftconvolve(z,ir)[:len(z)]; z=z+r/np.sqrt((r**2).mean()+1e-12)*np.sqrt((z**2).mean())*10**((room+8)/20); f=int(.5*sr); z[-f:]*=np.linspace(1,0,f)**1.5; return z*.92/max(1e-9,abs(z).max())
if __name__=='__main__':
    x,sr=sf.read(sys.argv[1]); a=[float(v) for v in sys.argv[3:]]; sf.write(sys.argv[2],dread(one(x),sr,*a),sr)
