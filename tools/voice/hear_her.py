# what does a machine understand? hear.py files…
import sherpa_onnx,soundfile as sf,sys,numpy as np
D='/home/claude/tts/asr/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17/'
R=None
def hear(x,r):
    global R
    if R is None: R=sherpa_onnx.OfflineRecognizer.from_sense_voice(model=D+'model.int8.onnx',tokens=D+'tokens.txt',language='ko',use_itn=False,num_threads=2)
    s=R.create_stream(); s.accept_waveform(r,x); R.decode_stream(s); return s.result.text
if __name__=='__main__':
    for f in sys.argv[1:]: x,r=sf.read(f,dtype='f4'); print(f.split('/')[-1],'|',hear(x,r))
