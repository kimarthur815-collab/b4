# a voice that does not come with the model (Supertonic 3 as sherpa-onnx packs it): the gentle one, some of the young one, a little of the airy one, and a step away from the brisk one -> voice.bin with this one voice in it
import numpy as np,struct,os
D='/home/claude/tts/st/sherpa-onnx-supertonic-3-tts-int8-2026-05-11/'; O='/home/claude/tts/soft/model/'; os.makedirs(O,exist_ok=True)
b=open(D+'voice.bin','rb').read(); T=np.frombuffer(b,'<f4',10*50*256,48).reshape(10,50,256); P=np.frombuffer(b,'<f4',10*8*16,48+512000).reshape(10,8,16) # F1..F5, M1..M5
soft=lambda A:(.5*A[4]+.35*A[1]+.15*A[2]+.3*(A[4]-A[3]))[None].astype('<f4')
open(O+'voice.bin','wb').write(struct.pack('<6q',1,50,256,1,8,16)+soft(T).tobytes()+soft(P).tobytes())
for f in os.listdir(D):
    if f!='voice.bin' and not os.path.exists(O+f): os.symlink(D+f,O+f)
