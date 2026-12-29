# to listen to. pair.py all out.mp3 : the new lines one after the other. pair.py two out.mp3 0 6 16 … : a number, that line as it is now, a tick, the new one. the numbers are said by the guard (NUM=1 make.py), so that nobody takes them for her
from swap import *
how,out=sys.argv[1:3]; B=picks([]); P=[np.zeros(int(.4*R))]; T=[]; still=lambda s:np.zeros(int(s*R)); f=np.arange(int(.05*R))/R; tick=.10*np.sin(2*np.pi*880*f)*np.hanning(len(f)); new=lambda k:dress(load(f'{WORK}/cut/{B[k]}.wav'))[0]
at=lambda: (lambda s:f'{int(s//60)}:{int(s%60):02d}')(sum(map(len,P))/R)
if how=='all':
    for k in sorted(B): T.append((at(),k,K[k])); P+=[new(k),still(.8)]
else:
    for i,k in enumerate(map(int,sys.argv[3:]),1):
        T.append((at(),i,k,K[k])); x=trim(load(f'{WORK}/say/num_{i}.wav')); P+=[x/np.sqrt((x[np.abs(x)>.02]**2).mean())*.07,still(.45),game(k),still(.35),tick,still(.35),new(k),still(1.0)]
x=np.concatenate(P); subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(R),'-ac','1','-i','-','-b:a','128k',out],input=x.astype('f4').tobytes(),check=True); print(round(len(x)/R,1),'s'); [print(*t) for t in T]
