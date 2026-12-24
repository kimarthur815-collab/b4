import subprocess,numpy as np,cv2,sys
from scipy.signal import spectrogram
def load(f,sr=32000): b=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout; return np.frombuffer(b,np.float32).copy()
if __name__=='__main__':
    O=[]
    for i in sys.argv[2:]:
        x=load(i); d=len(x)/32000; f,t,S=spectrogram(x,32000,nperseg=1024,noverlap=700); S=10*np.log10(S+1e-10); k=(f<12000); S=S[k][::-1]; im=np.clip((S+95)/65*255,0,255).astype(np.uint8); im=cv2.applyColorMap(cv2.resize(im,(420,150)),cv2.COLORMAP_MAGMA); e=np.sqrt(np.convolve(x*x,np.ones(800)/800,'same'))[::max(1,len(x)//420)][:420]; e=e/(np.abs(x).max()+1e-9); 
        for a in range(len(e)-1): cv2.line(im,(a,148-int(e[a]*70)),(a+1,148-int(e[a+1]*70)),(255,255,255),1,cv2.LINE_AA)
        cv2.putText(im,f'{i.split("/")[-1]} {d:.1f}s pk{np.abs(x).max():.2f} rms{np.sqrt((x**2).mean()):.3f}',(5,14),0,.40,(255,255,255),1,cv2.LINE_AA); O.append(im)
    n=4; O+=[np.zeros_like(O[0])]*((-len(O))%n); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(O[k:k+n]) for k in range(0,len(O),n)]))
