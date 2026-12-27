import sherpa_onnx,numpy as np,soundfile as sf,sys,json
D='/home/claude/tts/st/sherpa-onnx-supertonic-3-tts-int8-2026-05-11/'
def load():
    c=sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(supertonic=sherpa_onnx.OfflineTtsSupertonicModelConfig(duration_predictor=D+'duration_predictor.int8.onnx',text_encoder=D+'text_encoder.int8.onnx',vector_estimator=D+'vector_estimator.int8.onnx',vocoder=D+'vocoder.int8.onnx',tts_json=D+'tts.json',unicode_indexer=D+'unicode_indexer.bin',voice_style=D+'voice.bin'),num_threads=2,debug=False,provider='cpu')); return sherpa_onnx.OfflineTts(c)
def say(t,text,sid=0,speed=1.,steps=12,seed=None):
    g=sherpa_onnx.GenerationConfig(); g.sid=sid; g.num_steps=steps; g.speed=speed; g.extra['lang']='ko'
    if seed is not None: g.extra['seed']=str(seed)
    a=t.generate(text,g); return np.array(a.samples,dtype='f4'),a.sample_rate
if __name__=='__main__':
    t=load(); print('speakers',t.num_speakers,'rate',t.sample_rate)
    for sid in range(t.num_speakers):
        x,r=say(t,'그날부터 여기 계속 서 있었는데, 아무도 저를 안 봤어요.',sid,.95); sf.write(f'/tmp/vox/s{sid}.wav',x,r); print(sid,len(x)/r,abs(x).max())
