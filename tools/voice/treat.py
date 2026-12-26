# treat.py outdir k=v... : all lines of p1/best.json through dread(), as they will be in the game
import json,sys,os,soundfile as sf
sys.path.insert(0,'/home/claude/b4-no-exit/tools/voice'); src=open('/home/claude/b4-no-exit/tools/voice/deal.py').read().split('O={}; n=0')[0]; exec(src.replace("os.path.abspath(__file__)","'/home/claude/b4-no-exit/tools/voice/deal.py'"))
T='/home/claude/tts'; out=sys.argv[1]; os.makedirs(out,exist_ok=True); kw={a.split('=')[0]:float(a.split('=')[1]) for a in sys.argv[2:]}; only=None
exec([l for l in open('/home/claude/b4-no-exit/tools/voice/deal.py').read().split('\n') if l.startswith('SLOW')][0])
for k,p in json.load(open(f'{T}/p2/best.json')).items():
    sr=24000; x=trim(load(os.path.join(T,p),sr),sr,lead=.05); x=dread(x,sr,SLOW.get(k,1.06),**kw); x=loud(trim(x,sr,lead=.10,tail=.45),-16); sf.write(f'{out}/{k}.wav',np.tanh(x*1.15)/1.05,sr)
