# the building site as an orchestra: steel, concrete, a chain, and the lowest strings of a piano. all of it recordings
import sys; sys.path.insert(0,'/home/claude/film'); from seek_snd import *
from scipy.signal import resample_poly
W='/home/claude/work/beat/'; S='/home/claude/film/src/'
def raw(f): return dec(open(f,'rb').read())
def fit(x,sec,fo=.08): x=x[:int(sec*SR)].copy(); n=min(len(x),int(fo*SR)); x[-n:]*=np.linspace(1,0,n)**1.6; return x
def trim(x,th=.02): p=np.abs(x).max(); i=np.argmax(np.abs(x)>p*th); return x[max(0,i-40):]
def mix(*L): n=max(len(x)+int(d*SR) for x,g,d in L); y=np.zeros(n); [y.__setitem__(slice(int(d*SR),int(d*SR)+len(x)),y[int(d*SR):int(d*SR)+len(x)]+x*g) for x,g,d in L]; return y
def warm(x,k=1.6): return np.tanh(x*k)/np.tanh(k)
cow,bell,imp1,imp2,hat,kick,kick2,tom=[trim(raw(W+f+'.flac')) for f in('drum_cowbell','perc_bell2','perc_impact1','perc_impact2','hat_metal','drum_bass_hard','drum_heavy_kick','drum_tom_lo_hard')]
thud=trim(game('sounds','thud')); plate=trim(game('sounds','plate')); keys=trim(game('voices','keys1')); HALL=hall_(1.0,3600,9)
def strong(x):
    X=np.abs(np.fft.rfft(x[:int(.35*SR)]*np.hanning(int(.35*SR)) if len(x)>.35*SR else x)); f=np.fft.rfftfreq(int(.35*SR) if len(x)>.35*SR else len(x),1/SR); k=(f>150)&(f<3000); return f[k][np.argmax(X[k])]
print('cowbell',round(strong(cow)),'bell',round(strong(bell))); fc,fb=strong(cow),strong(bell)
N={}; D=146.83; NOTES=[1.0,1.18921,1.49831,1.78180]
for i,r in enumerate(NOTES):
    f=D*2*r                    # he: a heavy pipe
    a=rate(cow,f/fc); b=rate(bell,f*2/fb); c=flt(rate(imp2,.8*r**.3),60,2600)
    x=mix((norm(a),.62,0),(fit(norm(flt(b,200,5200)),1.1,.7),.30,0),(fit(norm(c),.45,.3),.55,0),(norm(rate(thud,.9)),.5,0)); x=fit(warm(norm(wet(x,HALL,.30)),1.5),1.15,.55); N[f'bc{i}']=norm(x,.86)
    f=D*4*r                    # me: the same tune an octave higher, a spanner on a thin pipe
    a=rate(cow,f/fc); b=rate(bell,f*1.5/fb); x=mix((norm(a),.60,0),(fit(norm(flt(b,400,7500)),.8,.6),.42,0),(fit(norm(flt(imp1,300,5000)),.10,.07),.35,0)); x=fit(warm(norm(wet(x,HALL,.20)),1.3),.85,.45); N[f'ba{i}']=norm(x,.80)
N['bk']=norm(fit(warm(mix((norm(kick),.9,0),(norm(flt(kick2,None,160)),.6,0),(norm(flt(thud,None,1500)),.5,0)),1.8),.42,.2),.92)
N['bs']=norm(fit(wet(mix((fit(norm(flt(imp1,140,7000)),.42,.3),.9,0),(norm(plate),.35,0),(fit(norm(flt(keys,1500,None)),.16,.1),.22,.004)),HALL,.35),.75,.4),.80)
N['bh']=norm(fit(flt(hat,3200,None),.11,.07),.5); N['bx']=norm(fit(flt(keys,1800,9000),.17,.1),.4)
import glob; pf=sorted(glob.glob(S+'audio-samples-piano-mp3-velocity8*/package/audio/D#2v8.mp3')+glob.glob(S+'audio-samples-piano-mp3-velocity8*/package/audio/D#1v8.mp3')); print(pf); 
p=trim(raw(pf[0]),.01); f0=77.78 if 'D#2' in pf[0] else 38.89; p=rate(p,73.42/f0); N['bn']=norm(fit(warm(norm(flt(p,38,950)),1.7),1.3,.5),.85)
N['bt']=norm(fit(rate(cow,D*4/fc),.12,.07),.6)
# a hammer that is thrown away: it hits, jumps and lies there ringing
r1=fit(norm(flt(rate(bell,.82),250,8000)),1.6,1.0); h=mix((norm(rate(cow,.93)),.6,0),(r1,.55,0),(fit(norm(imp1),.3,.2),.6,0),(norm(rate(thud,1.1)),.6,0)); N['hm0']=norm(fit(wet(h,GAR,.55),2.4,1.2),.92)
h=mix((norm(rate(cow,1.12)),.55,0),(fit(norm(flt(rate(bell,1.05),300,8000)),.7,.5),.4,0),(norm(rate(thud,1.4)),.4,0)); N['hm1']=norm(fit(wet(h,GAR,.45),1.3,.7),.7)
O={}
for k,x in N.items(): b=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ac','1','-ar',str(SR),'-i','-','-c:a','libmp3lame','-b:a','80k','-f','mp3','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stdout; O[k]=base64.b64encode(b).decode(); print(k,round(len(x)/SR,2),'pitch',round(strong(x)),'rms',round(float(np.sqrt((x[:int(.2*SR)]**2).mean())),2),end=' | ')
json.dump(O,open('/home/claude/b4-no-exit/m/d/beat.json','w'),separators=(',',':')); print('\n',os.path.getsize('/home/claude/b4-no-exit/m/d/beat.json')//1024,'KB')
np.savez('/tmp/beat_n.npz',**N)
