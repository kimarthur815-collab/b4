import subprocess,numpy as np,cv2,sys
from scipy.io import wavfile
from scipy.signal import spectrogram
def load(i,sr=22050): b=subprocess.run(['ffmpeg','-v','error','-i',f'raw/{i}.wav','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout; return np.frombuffer(b,np.float32).copy()
if __name__=='__main__':
    O=[]
    for i in sys.argv[2].split(','):
        x=load(i); d=len(x)/22050; f,t,S=spectrogram(x,22050,nperseg=1024,noverlap=768); S=10*np.log10(S+1e-10); k=(f<9000); S=S[k][::-1]; im=np.clip((S+95)/65*255,0,255).astype(np.uint8); im=cv2.applyColorMap(cv2.resize(im,(420,150)),cv2.COLORMAP_MAGMA); cv2.putText(im,f'{i} {d:.1f}s pk{np.abs(x).max():.2f} rms{np.sqrt((x**2).mean()):.3f}',(5,14),0,.42,(255,255,255),1,cv2.LINE_AA); O.append(im)
    n=4; O+=[np.zeros_like(O[0])]*((-len(O))%n); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(O[k:k+n]) for k in range(0,len(O),n)]))
