import sys; sys.path.insert(0,'/home/claude/vl'); from lib import *
import glob,json
o={}
for d,p in (('cello','Strings/Cello Section/susvib/*.wav'),('viola','Strings/Viola Section/susvib/*.wav'),('violin','Strings/Violin Section/susVib/*.wav')):
    for f in sorted(glob.glob(R+p)):
        x=load(f[len(R):]); m=x.mean(1); s=m[int(1.0*SR):int(1.0*SR)+32768]*np.hanning(32768); a=np.fft.irfft(np.abs(np.fft.rfft(s,65536))**2)[:4000]; lo,hi=(45,820) if d=='cello' else (30,420) if d=='viola' else (20,300); k=lo+np.argmax(a[lo:hi]); h=k+.5*(a[k-1]-a[k+1])/(a[k-1]-2*a[k]+a[k+1]); fr=SR/h; o[f[len(R):]]=round(69+12*np.log2(fr/440),2); print(f.split('/')[-1],round(fr,1),o[f[len(R):]],round(len(x)/SR,1),'rms %.3f'%np.sqrt((x[SR:3*SR]**2).mean()))
json.dump(o,open('/home/claude/cut/pitch.json','w'))
